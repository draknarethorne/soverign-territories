# 2026-12-10: art open topics

**Status:** holding (workflow stream backlog; none of these items is Queue
focus. Select or transfer an item into the
workflow stream's active
[Phase 1a and Phase 2 plan](2026-12-22-art-base-sets-phase-1a.md) at a workflow-stream gate.)

**Stream:** the workflow stream (Beacon leads). This file holds open art and
workflow questions, debt and later ideas that are not part of the base-sets
mechanism. It is a backlog, not a second active plan; base-set work stays in
the base sets plan.

**Origin:** the December 10 closeout of the archived
[source-driven art pipeline plan](_archive/completed/2026-12-03-source-driven-art-pipeline.md).
Each item names the section there that holds its evidence. The user asked
for this home: "we could create another art related
open-issues-question-topics.md to hold those things".

## Template and tag rationalization

- [ ] **P2 either** AT1 Resolve embedded `{{FOOTWEAR}}` and `{{SHEEN}}`
  tokens in pose-only pieces at Alpha. `gen_prompt.py` fills those slots
  only when the template has an underlayer or base-layer slot, so pieces
  such as most lingerie sets, `halter-bikini` and `one-piece-swimsuit` fail
  visibly at Alpha. 276 catalog cards work around it by naming
  `components.footwear` and `components.sheen`. Generic fix candidate:
  resolve embedded slot tokens from the selected pieces, then drop the
  workaround components. Evidence: the archived plan's WFP4 outfit proof
  and library outfit catalog (December 9). **Gate:** before base-set
  wardrobe recipes (BS2a) settle, so bases do not inherit the workaround.
- [ ] **P3 either** AT2 Decide the `pose-*-human` default template view.
  611 cards rely on it. Keep it as a documented default, or name the
  template in each recipe once base sets hold those recipes. Evidence: the
  archived plan's WFP5 progress (December 9).

## Data decisions

- [ ] **P3 you** AT3 Delete or keep the 9 `silk-crouch-{3qg,3qr,a}` cards,
  which duplicate `silk-{3qg,3qr,a}` (same components and template).
  Evidence: the archived plan's 1_Alpha pose-group folders (December 9).
  With base sets this becomes one decision per base recipe, not per hero.
- [ ] **P3 you** AT4 Drakness Bare Figure denoise: the December 9 deploy
  moved her hand-tuned 0.8 to the 0.9 default. Add a card override if 0.8
  was intended. Evidence: the archived plan's template-driven denoise
  section.

## Review of existing output

- [ ] **P3 you** AT5 Review the 12 retained Angel Primes FireRed Alpha
  renders and the 73 untouched Angel Primes `zz_Candidates`; say what to
  keep. Nothing indexes or removes them. Evidence: the archived plan's
  FireRed simplification and WFP5 R1d-finals progress.

## Later capabilities

- [ ] **P3 either** AT6 Schema-aware editor for art and animation JSON
  (`extends`, custom policies, assemblies, base-set replace and extend), so
  other contributors can edit data without hand-checking the schema. Was
  WFC2. **Gate:** base-set migration (BS5) settles the data shape.
- [ ] **P3 either** AT7 Generated workflows leave git. Deferred December 8
  (decision "F"): untracking made the other machine's pull delete its
  generated workflows until someone ran `make` by hand. Revisit only with a
  process that needs no manual step on another machine. Base sets raise the
  stakes: full catalogs multiply generated files about 3.9 times. Evidence:
  the archived plan's December 8 step-back decision F.
- [ ] **P3 either** AT8 Opt-in watcher. WFP1 chose a watcher as the final
  target; the December 8 re-scope made the manual `refresh` the delivery
  and left the watcher as a holding item. No restart catch-up, locking or
  ownership database until it is separately enabled. Evidence: the
  archived plan's WFP5 record.
- [ ] **P3 either** AT9 Sync the codex pages with identity data.
  `audit codex --check` reports copied art-identity text as informational
  since December 7; roster and card facts still fail. Deferred to a future
  plan. Evidence: the archived plan's WFP5 R1a-R1c progress.

## Standardisation follow-ups (December 11)

Found during the
[standardisation prototype](../design/art-base-sets.md#standardisation-prototype-v2-december-11);
no base-sets exit criterion depends on them. Evidence comes from the
[prototype](../../prototypes/art-workflow-sources/README.md) drift inventory
and naming check (local scratch).

- AT10 Angel "WARDROBE TEST" cards: transferred December 11 to BS1e in
  the [art base sets plan](_archive/completed/2026-12-10-art-base-sets.md), because the
  decision changes coverage and gating.
- AT11 Angel intent per character: transferred and resolved December 11
  in BS1e; each Angel counters her or his same-element rival's class, as
  recorded in the [Angel codex](../codex/heroes/angel_primes_codex.md#classes).
- [ ] **P3 either** AT12 Generic-hero test content: `sovereign-females/female`
  holds 76 scenes and 74 videos, 65 and 63 of them found nowhere else.
  Sovereign Test is now the permanent test workspace; the generic heroes
  keep `female` and `male` (December 14, reversing the Evette and Kris
  rename). For each item, move it to Sovereign
  Test, retire it or keep it as generic-hero content.
- AT13 output subsections moved to BS1e in the
  [base sets plan](_archive/completed/2026-12-10-art-base-sets.md) on December 12: Harbor
  showed that 83 outputs re-file only because a base sibling appeared, so
  the rule must be decided before migration.

## Workflow V2 follow-ups (December 14)

Placeholders from the
[comfy-filename-naming prototype](../../tools/workflows/sovereign_territories_nodes/DESIGN-NOTES.md)
that Workflow V2 (BS8 in the
[base sets plan](_archive/completed/2026-12-10-art-base-sets.md)) does not need first. They
keep the off-topic ideas visible without pulling them into Phase 1.

- [ ] **P3 either** AT14 Embedded identity record (`st_identity` in each
  PNG): raise it with the likeness owner (Harbor's lane) through a
  collaboration note once the new likeness naming settles. It covers the
  lookup order for source and generated images and whether to re-tag
  images whose metadata was stripped.
- [ ] **P3 either** AT15 Workflow-path placeholders (`{workflow}`,
  `{workflow_dir}`, `{engine}`) for hand-made test workflows: check what
  the installed ComfyUI frontend exposes before relying on it.
- [ ] **P3 either** AT16 Other node ideas: an identity-aware loader that
  lists a person's prepared photos, and a review preset node for batch,
  seed and size.

## Base-set follow-ups (December 16)

- [ ] **P3 either** AT17 Hero-level default items. A hero should name its
  standard pieces (jewellery, footwear and similar) in one place, as
  `defaultFootwear` and `defaultUnderlayer` already do for the A-pose,
  rather than through per-hero signature files. For now (BS5a, December
  16) a hero's standard jewellery is its
  `{HERO_DIR}/jewelry/{hero}-signature-jewelry.json` file, which base
  recipes list first with a library fallback. Revisit the identity-field
  approach after the base-set migrations. Raised by the user on December
  16; no exit criterion depends on it.

## Cleanup follow-ups (December 19)

- [x] **P2 you** AT18 Clean up local backups and scratch after the
  refactor settles. Deploy and pull back up every replaced workflow under
  `B:\Sovereign Territories\_backup\<stamp>\<workspace>\`. The December 19
  deploy alone added about 17,000 files (about 699 MB), and an older
  `library-20261020-222038` holds about 5.8 GB. Steps:
  1. Inventory the backup stamps, the repo `tmp\` folders and the
     superseded workflow archives.
  2. Preview what would be removed and what would be kept.
  3. Delete only after the user approves.
  `B:\Sovereign Territories` is being sunset in favour of the
  Universe-based layout, so decide where backups should live before
  pruning. Gate: after the Universe mirror and the input realignment
  (BS0b), so backups from that pass are covered. Raised by the user on
  December 19; no exit criterion depends on it.

  **Progress (December 22):** The user-approved repository `tmp\` pass is
  complete. Thirteen prototype runs and four workflow/audit evidence folders
  were moved to ignored `_local\evidence\`; before/after SHA-256 manifests
  matched. Removed the 23 specified disposable folders (17 deep Python temp
  fixtures each held only the same 7-byte `photo.jpg`), eight additional
  Python temp trees, 16 pre-change backup folders, 12 archive-only folders,
  two generated/cache folders and 233 loose root files (168 logs, 65 other).
  Preserved `base_model`, `deploy-preview`, `wfp`, `zz-regen`,
  `female-compare` and `node-sync-1221`. No workspace backup folders were
  touched. AT18 remains open for its gated workspace-backup disposition.

  **Progress (December 23):** The user approved removing whatever was not
  needed, with anything an active or recent document still needed moved to
  `_local`. No tracked file needed any remaining `tmp\` entry: `base_model`
  is regenerable prototype scratch (`ART_PROTOTYPE_SCRATCH` default), the
  empty test roots (`retire-proof`, `storage-reuse` and others) are recreated
  by their tests, and the six preserved folders and the rest were
  unreferenced. `tmp\` is now empty and nothing moved to `_local`. Workflow
  backups now stay with each install (AT21). The user then approved
  deleting the 57 old workflow backup stamps (Nov 27 to Dec 22, about
  5.2 GB) and `library-20261020-222038` (about 5.8 GB) under the archived
  `B:\Sovereign Territories\_backup`; that folder is now empty. The same
  day the user retired the legacy `zz_` migration code (deploy
  `--prune-customs` `zz_` moves, pull's `zz_` refusal, the `legacy-zz`
  status row); `zz_` folders are still never touched.
  Harbor's `tmp\` (December 23, user): the scratch was deleted, about 4 GB,
  including `prep-profile`. The items that tracked documents cite as
  `tmp\…` (likeness performance, recovery and run evidence) moved to
  ignored `_local\evidence\harbor-tmp-20261223\`, keeping their names.
  Only `harbor-regen` stays, until the branch is accepted.
- [ ] **P3 either** AT19 `status` is slow on large workspaces: before V2 it
  ran past 6 minutes, and on December 21 `status -w "Sovereign Test"`
  (about 6,500 workflows) used 15 CPU-minutes without finishing and was
  stopped. Profile it before changing it. The pilot was verified with a
  direct file count instead. No exit criterion depends on it.
- [x] **P3 either** AT21 Workspace backup home. Until December 23,
  `productionRoot` named the archived `B:/Sovereign Territories`
  ([Universes are the library](2026-11-05-priority-reset.md#dec-22-universes-are-the-library)),
  so the
  [Harbor regeneration handoff](../handoffs/_archive/completed/2026-12-22-harbor-workflow-regeneration/README.md)
  required `--workspace-backups`. It now names the Universes folder with
  `paths.currentLibrary` selecting the active Universe
  ([library roots](../design/likeness-processing-future-state.md#library-lifecycle-scenarios-dec-10-direction)),
  so deploy and pull without that flag back up into the current Universe's
  `_backup`. Still to decide with AT18: whether workflow backups belong in
  a photo library at all (workspace-local by default, or a `_local` root).
  Raised by Beacon on December 22; no exit criterion depends on it.
  December 23: the user recalled deciding this. The November 24 session
  chose per-workspace backups without heavy duplication ("Each workspace
  probably should have it's own backup"), which `--workspace-backups`
  implements (`<install>/.sovereign/workflow-backups/<run>/`, pruned by
  `bin\prune-backups.cmd`). **Closed December 23 (user):** "each
  install\.sovereign is the location for retired things, backups and other
  things", separate from a Universe's own backups. Deploy, pull, `nodes`
  and `inputs` now always back up there (`--workspace-backups` is a no-op),
  and each new run prunes that workspace's runs older than 7 days, keeping
  its newest earlier run
  ([workspace backups](../../workflows/README.md#rules-worth-knowing)).
- [ ] **P3 either** AT22 Video-prompt outfit summaries cut at a fixed
  length, which can end mid-clause. After the December 19 Wardrobe
  body-showcase pass (`99a92be4c9`), the one-shoulder gown's MiniMax line
  reads "a sculpted draped bodice plunging diagonally from the," (for
  example `prompts/angel-primes/female/Angelica/Angelica_Video_Bond.txt`).
  Cut at a clause boundary (comma) instead, and add a structural prompt test.
  Raised by Beacon on December 22 while regenerating 395 MiniMax workflows;
  no exit criterion depends on it.
- AT24 moved to SC4 in the
  [ST ComfyUI tools plan](2026-12-30-st-comfyui-tools.md) (December 30,
  user, final branch review: one owner for regeneration speed and
  ergonomics); the record below is kept as history.
  Regeneration and deploy ergonomics (Harbor,
  December 23,
  [regeneration progress](../collab/2026-12-22-harbor-beacon-sync/messages/20261223T025736Z-agent-9ef732fda074-regeneration-progress.md)):
  (1) `bin\prompts.cmd` writes and reports every prompt file; compare bytes
  first so its counts mean something; (2) one read-only drift check
  (prompts, both `make` engines, V2 templates; non-zero on drift) to replace
  the handoff's five step-2 commands, usable in CI; (3) one deploy over all
  active workspaces with a summary table instead of one command per
  workspace. (4) `status.cmd --workspace <ws> --backup RUN` on a run ID that
  an apply printed but never created (new files only, so no backup) exits 1
  with a `FileNotFoundError` on a mangled path (`20261223:015210- 203756`);
  it should report that the run has no backup and keep the ID intact
  (Harbor,
  [regeneration report](../collab/2026-12-22-harbor-beacon-sync/messages/20261223T082056Z-agent-9ef732fda074-regeneration-report.md)).
  `productionRoot` is AT21; the mutation `--case` selector was
  added December 23. Whether generated output stays tracked is the user's
  policy call. No exit criterion depends on it.

## Workflow V2 prototype next phase (December 22)

- AT20 transferred December 22 to the
  [Workflow V2 prompts prototype](2026-12-22-art-workflow-v2-prompts-prototype.md), with its gate
  updated to the base-set Phase 1 exit.

## Base-set transfers (December 22)

Moved from the [art base sets plan](_archive/completed/2026-12-10-art-base-sets.md#phase-1-rescope-and-exit-december-22)
when the user rescoped Phase 1; no exit criterion depends on them.

- [ ] **P3 either** BS2d Edit-series tuning, transferred from WFC1 on
  December 10 and from the base-set plan on December 22; the recipes now live in base sets. Background and Cleanup
  should keep as much of the original person as possible (including
  expression, which some outputs lose), changing only the selected
  attributes such as hair, eyes, bust and body. Review the Edit-series
  template inconsistencies. Add a shared face custom policy to the
  `edit-custom-<family>-<target>` suite with a reusable base that keeps the
  incoming face, expression and hairstyle more reliably. Decide which base
  piece it extends (`preserve-face-expression-makeup.json` is selected; the
  user edited `preserve-face-makeup.json` as a trial patch), whether
  hairstyle belongs in `hair_policy`, and how Background, Deluxe and Pose,
  which select no face policy, render it. Source: December 4 Edit-series
  tuning chat. **Gate:** the user's tuning session and base-piece decision.
- [ ] **P3 you** BS3d Placeholder (from the base-set plan): normalize hero identity file naming.
- [ ] **P3 either** AT23 Remove the stale "WARDROBE TEST" notes. The
  Angel WARDROBE TEST item (BS1e, from AT10) closed on December 22 as
  resolved by the BS5a wardrobe work, but 302 notes remain: 139 in
  `_base_sets/female/4_Wardrobe`, 71 in `_base_sets/male/4_Wardrobe` and
  the rest in set and character cards. Prompt assembly does not read
  `notes`, so a prompt dry run should report no change. Raised by the user
  on December 22; no exit criterion depends on it.

## Base-set follow-ups (December 23)

- [ ] **P3 you** AT25 Table recipes beyond character scenes. After BS1g
  (December 23) the user wants to discuss (1) the generation flow of a
  table scene compared with concrete scenes declared in a base set, so that
  converting more folders never quietly removes scenes (today an uncovered
  row fails validation; every other base recipe reaches every eligible
  hero), and (2) where else the table concept should extend: celebration,
  realm and haunt are already planned for G16; other areas are open.
  Reusable `_settings/materials.json` may serve more generators.
  **Gate:** the user's discussion.
- [ ] **P3 either** AT26 `library_audit.py` counts piece use from physical
  card files in `_sets` and `heroes` only. Since the base sets, a shared
  recipe in `_base_sets` is not counted, nor is its reach to every
  eligible hero, and its files are walked as if they were library pieces.
  Count use through the expanded cards (`base_sets`) and skip
  `_base_sets` as a piece folder. Found while retiring the `_kits`
  (BS3c, December 23). **Gate:** before the audit next informs library
  growth.
- [ ] **P3 either** AT27 CI and tool versions. `.github/workflows/quality.yml`
  uses `actions/checkout@v4`, `actions/setup-python@v5` and
  `actions/setup-node@v4` with `node-version: '20'`. GitHub's runners now
  run these on Node.js 24 with a deprecation warning, and Node 20 is past
  end-of-life. Move to current majors (checkout v5+, setup-python v6+,
  setup-node v5+ with Node 24), check that no removed input (such as
  `pip-install`) is used, run `pre-commit autoupdate` for the hooks, and
  match the local Node version on both machines. Found on PR #3
  (December 28). **Gate:** the next branch; one passing CI run.

## Branch-close transfers (December 30)

- [ ] **P3 you** AT28 ST Folder Queue node (was BS8c9 in the
  [art base sets plan](_archive/completed/2026-12-10-art-base-sets.md), moved by the user in
  the December 30 branch review). The node's **Queue folder** button
  queues the open workflow once per image in a chosen input folder; it is
  installed in every active workspace and every V2 workflow carries it,
  but the user's ComfyUI try never happened. Harbor's ST Batch and ST
  Queue tabs now also choose images and queue across them (see the
  [ST ComfyUI panels](../design/st-comfyui-panels.md)). Decide whether to
  keep, merge into the tabs or retire the node (retiring it also drops it
  from the V2 template and converted workflows). **Gate:** the user tries
  both, or the ST tools plan touches image selection again.
- [ ] **P3 you** AT29 Protected, non-swappable slots. Raised by the user
  on December 30, during the
  [generator and ComfyUI consistency](2026-12-22-art-workflow-v2-prompts-prototype.md#generator-and-comfyui-consistency-december-30-beacon)
  review. Some curated workflows, such as signature outfits, might mark a
  slot as fixed, either in the art data or by a naming convention. For
  now every swappable slot stays open in every pre-generated workflow.
  **Gate:** the user wants protection after seeing PV1 or PV8 working.
- [ ] **P3 you** AT30 Drop the engine from workflow filenames. With
  SC13-D11 in the [ST ComfyUI tools plan](2026-12-30-st-comfyui-tools.md#decisions),
  the prefix node takes the engine from the workflow's model and warns
  when the name says another one. The user may later remove the
  `<Engine>` word from generated names (`source_naming.workflow`) and
  always look the engine up from the model. This changes every workflow
  name, the batch scripts and render filenames. The user's candidate
  standard is the super-short name (`0b_Background_Basic` in
  `0b_Background/`): no hero or engine, with the path and model supplying
  them (ST tools plan sources, December 30). The user expects this to be
  a fast follower to SC13 and wants a before-and-after view of the whole
  generation and rename first. Losing some Git history is acceptable but
  should be limited, for example with a rename-only commit (ST tools plan
  sources, December 30). The SC13h audit can produce that view.
  Guiding principle (SC13-D18, December 30): a short name drops the hero,
  the engine and any leading word the folders above its own already show,
  keeps its own folder's name, and the label adds the last stage word
  when missing. `bin\audit.cmd prefix` lists every generated workflow's
  short name and examples per folder shape. On December 30 Sovereign Test
  gave 0 duplicates and 0 output collisions; `3_Footwear/*/prime`,
  `4_Outfits/celestial/covered/...` and plural stage words need a look.
  Re-audit every generated set as the folders change.
  The principle is a concept only. Just before AT30 work starts, the user
  wants a deeper audit (ST tools plan sources, December 30):
  - For each row, show the full directory, today's workflow file name and
    the short name.
  - For every word dropped or added, show the rule that did it (hero,
    engine, folder above, stage word added). Example:
    `4_Wardrobe/showcase/photo/daily/Female_Qwen_Showcase_Photo_Bathroom_Selfie`
    loses `Showcase` and `Photo` (folders above `daily`) and gains
    `Wardrobe` (last stage word).
  - Cover enough samples from every series, `7_Video` and other
    less-visited sets included.
  December 31 (user, in the ST tools plan's SC17 source): consider short
  names together with V3's switch of default engine to Qwen21
  ([SC17f](2026-12-30-st-comfyui-tools.md#sc17-template-versions)); an
  engine-free main-folder name needs no rename when the default changes.
  Later that day (user): "eventually the workflow we generate is free of
  engine names and the engine names only appear in the output files"; the
  ST tabs handle the engine and version. V3 is the first version to take
  short names (TV-Q2 in the
  [versions design](../design/workflow-template-versions.md#open-questions)).
  Deeper audit built December 31: `prefix_audit.py` also writes
  `<workspace>-<time>-at30.md`, every generated workflow by series with its
  directory, today's name, the short name, the output file name and each
  `-word`/`+word` rule. First findings (Sovereign Test, 3,419 workflows,
  0 duplicates, 0 collisions): the scene label drops `Scene` and adds the
  plural `Scenes`, and `1_Alpha/4_Outfits` names lose a bare `4` and
  `Outfit`, which are worth a look before adoption.
  January 1 (user: "go ahead and I'll review after"): adopted for V3 only.
  `make --version V3` writes the first 45 V3 workflows (Female `0_Edit`,
  Qwen21) with short names under `workflows/_v3/`, keyed by path; their
  resolved output names keep the engine (`drakness_Qwen21_Edit_Background_<id>`)
  with 0 collisions. V2 names are unchanged. The user reviews the names
  and the audit findings after the fact.
  - Then decide whether the rule was mis-stated or misunderstood, and
    whether art directories and art `.json` file names need renaming.
  - Possibly add generator warnings when an output file name loses too
    much because an art file or directory is poorly named.

  **Gate:** SC13 is delivered, the deeper audit is reviewed with the
  user, and the user chooses when.
- [ ] **P3 you** AT31 Output folders for swappable selections. As
  dynamic workflows replace some pre-generated ones, the output path may
  need to follow the selections made at run time (pose, background and
  other swappable slots) instead of the workflow name; Beacon's PV
  decision 5 already maps a chosen pose to `{variant}`. The SC13 node
  already lets a filled variant override the path's (SC13-D5), so a
  selection could set it without a new naming rule; the name and label
  still follow SC13-D18. The user wants to
  see the combinations and their output first (ST tools plan sources,
  December 30). **Gate:** PV1 or PV8 output is reviewed and the user
  chooses an organization.
- [ ] **P3 either** AT32 Face and identity keep statements. Raised by the
  user on December 31 when the FireRed Prime face lock was retired: every
  workflow that must keep the face needs explicit wording to keep the face
  and identity, written once and placed by template, not left to an
  engine-only prefix. Today the shared
  [`preserve-face-shape` piece](../../data/art/reference/appearance/preserve-face-shape.json),
  the optional Alpha `face_policy` anchor and per-template "preserve"
  sentences cover it unevenly. Work it with the PV10 tag and placement
  refresh: list the templates and stages that should keep the face, choose
  one wording (a piece in a named slot), and give each such template that
  slot. **Gate:** the PV10 template refresh reaches these templates and the
  user approves the wording and the template list.

## Not carried

- WFC3 outfit rollout per hero is superseded by base-set full catalogs (BS2a
  and BS5a): outfits come from shared recipes instead of per-hero copies.
- The December 8 footwear template "not yet deployed" note is resolved:
  later full refreshes deployed every workspace.
- Refresh-speed options moved to BS4a in the base sets plan.
