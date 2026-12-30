# 2026-12-03: source-driven art and animation pipeline

**Status:** done (archived December 10. WFP0-WFP6 are closed; WFP7 moved
to BS0 and WFI1/WFC1 to BS0b/BS2d in the
[art base sets plan](2026-12-10-art-base-sets.md), WFC2 and the
remaining follow-ups to the holding
[art open topics](../../2026-12-10-art-open-topics.md), and WFC3 is
superseded by base-set catalogs. See the
[December 10 closeout](#december-10-closeout). This is a historical record;
do not execute it as a backlog.)

**Stream:** the workflow stream. Library, likeness, Gallery and intake work
belong to the library stream's own active plan. This plan replaced the
manual prompts, workflow-placement, CLI simplification, finals and
reference rendering plans on 2026-12-03; every unfinished task from them
has a disposition in the
[transfer ledger](#transfer-ledger-2026-12-03) and the
[consolidation audit](../../../audits/2026-12-03-workflow-plan-consolidation.md).
New workflow-area ideas join this plan as backlog; they do not start a
parallel plan.

**Design:** the [art workflow generation design](../../../design/art-workflow-generation.md)
owns target behavior, exceptions, failure cases and acceptance scenarios.
The [Angel Primes audit](../../../audits/2026-12-02-deployed-workflow-structure.md)
owns observed placement evidence and the user's stated preference.

## Outcome

Dropping a valid art or animation JSON file into a `_sets` folder produces
its prompt and workflow and deploys it to every workspace whose selected
source subtree contains it, at the same source-relative folder, with no
per-file or per-workflow configuration. Moves and renames follow the source.
Generated prompts have a separately reviewed one-time flat-storage migration;
existing flat repository workflow directories stay unchanged. Source-family
moves then leave intermediate directories and filenames fixed; source
filename renames change canonical generated names. Art and animation follow identical discovery, placement and
output-prefix rules; there is no video exception.

Priorities, in the user's order:

1. Dynamic support for new, moved and renamed source files, with workspace
   placement following the source location.
2. Flat generated repository files, accepting history loss on renames that
   cannot be detected automatically.
3. Simplification: remove workspace- and workflow-specific placement logic
   and its configuration, and consolidate or retire steps proven unnecessary.

Known managed files are replaced or moved automatically with recoverable
backups. Unknown or hand-placed files (for example the two retained Angelica
`Alpha_2_Bare` workflows) are reported, never removed. Logging, console
progress and phase timings are part of each phase, not a later add-on.

## Boundaries

- Preserve curated art and animation JSON wording, IDs and hand-maintained
  data; reorganize only through reviewed move maps.
- Preserve manual `zz_` work, existing rendered images and videos, frozen
  receipts and selected inputs.
- Each workspace migration and publication needs its own preview and
  approval. Tests and previews are not human acceptance.
- On-demand rendering (phase 8) adopts this plan's naming and prefix rules
  with its own top-level rendering folder; there is one output convention,
  not a competing R44 policy.
- Library, likeness, Gallery and intake work belong to Harbor's owners.

## Implementation phases and gates

These phases organize the WFP tasks below. Each phase ends with an inspectable
deliverable and focused checks. Later implementation or workspace rollout
still requires the relevant user approval.

| Phase | Existing owner | Deliverable and exit gate |
| --- | --- | --- |
| 0. Organize animation sources | WFP0 | Inventory all animation assemblies, intended phase/family paths and consumers; review a reversible move map, then organize sources and update directly affected path consumers. Verify one-to-one coverage, preserved content/IDs, discovery, references, prompt/prefix comparisons and required data checks. No workspace publication. |
| 1. Review and inventory | WFP1-WFP2 | Agree on remaining decisions; map consumers, existing placement configuration, migration risks and observability gaps. Produce a removal/retain ledger with concrete evidence and a bounded baseline measurement plan. No workspace writes. |
| 2. Contracts and validation | WFP3 | Specify common subtree selection, literal source-relative art/animation paths, shared output-prefix/subsection rules, identity/references and collision handling; update approved schema/validation with isolated checks before dependent code. |
| 3. Discovery and generation | WFP4 | Build the source processing record and fixture-test art/animation prompt/workflow generation with flat stable repository paths and compatibility; instrument discovery, validation and generation. Verify new/moved/renamed sources, inputs and shared prefix rules. Existing tracked prompt migration remains gated in phase 6. |
| 4. Reconciliation and operations | WFP4-WFP5 | Implement workspace ownership, recoverable transactions and common placement; add read-only preview, apply/check, console progress, correlated diagnostics and timings. Exercise collisions, manual edits, failures, multi-home outcomes and recovery in disposable fixtures. |
| 5. Automation and removal | WFP5 | Implement the approved enabled trigger, catch-up and dependency handling; retire obsolete placement-only branches, configuration and files after consumer migration. Update help/runbooks and verify the removal ledger and focused regressions. |
| 6. Migration review | WFP6 | Preview prompt migration, adoption and exact per-workspace changes, collisions, prefix differences, recovery and known orphan candidates. Obtain separate approval for each migration/publication scope; retain protected/manual work. |
| 7. Rollout and acceptance | WFP7 | Apply only separately approved batches, verify actual paths, logs, receipts, backups and no-op reruns, then obtain the user's visual/operational review. Record unresolved exceptions and measured results without claiming unmeasured speedups. |
| 8. Inputs | WFI1 | Hero input photo selection follows organized workspaces. On-demand rendering (was WFP8) moved to the [execution plan](../superseded-prompts/2026-12-07-comfyui-execution.md). |

WFP4 and WFP5 span phases because each owns a coherent existing task; the
phase gates separate their generation, reconciliation and automation slices.
Capture comparable timing evidence only with authorized bounded work; an
implementation decision or documentation review does not authorize a live
benchmark, unattended writer or workspace migration.

## December 8 WFP2 inventory closeout and Slice 5

WFP2's read-only inventory is complete. Its implementation checklists L2/L3
were mixed into inventory; their remaining command folds and removal work
belong to WFP5, with source/schema/scaffolder obligations still under
WFP3/WFP4. Transfer is not completion. WFP5 is the current small-increment
owner; the broader acceptance gate remains WFP7.

The inventory baseline is `91a882442d` plus the user's subsequent one-line
relaxed-standing pose wording reduction (preserved). No customs or generated
files were changed by the inventory. Earlier dated inventory gaps below are
historical; this section gives their final scope/disposition.

| Inventory | Verified result / disposition |
| --- | --- |
| Sources and references | 8,916 art and 956 animation sources; current art token resolution and animation art/action/camera/world chains resolve without errors. The December 7 pass also resolved all 2,631 reusable pieces. No flows are configured; keep flow behavior covered by fixtures, not a fictional live flow inventory. |
| Prompt storage and collisions | All 9,872 source-derived prompt paths are flat below Hero, with zero combined case-folded collisions. Preserve 13 `_reference` and 44 `_edit` prompts; neither requires a new naming or placement registry. |
| Repo workflows | Qwen 8,882; FireRed 2,974; MiniMax 956. Keep generated files tracked for cross-machine use. |
| Physical/projected paths | 45,413 source/prompt/workspace/projected paths checked; no reserved names, invalid characters, trailing dots/spaces, components over 255 characters or full paths over 259. Longest 202 characters. |
| Installed homes | Five installed active workspaces; no duplicate generated-name paths outside custom folders. Sovereign Dawn Series is active but absent; Sovereign Males, Drakn Bound and Elder Dragons are planned and absent. They are explicitly outside this machine's rollout, not an indefinite inventory gate. No other machine was inspected. |
| Manual/custom coverage | 242 current `zz_` JSONs: Sovereign Territories 4, Drakness 46, Angel Primes 127, Sovereign Females 1, Drakn Sisters 64. Includes nested/arbitrary names, 73 Candidates, 16 Snaps and 38 lowercase shots. All inventoried Save nodes are SaveImage. Generated/custom basenames may coexist; role plus relative path, not basename, owns a custom. |
| Old stores | 102 masters: `_curated` 43, `_test` 7, `_shots` 52. 70 have exact JSON equivalents inside workspace `zz_` folders; 32 do not (seven Drakness tests, 25 older Angelica shots). Preserve all 32 byte-identically; do not infer that a newer shot preserves its older version. |
| Recovery evidence | Latest workspace-local receipts verified: Drakness `20261208-180431-445186` (24), Angel Primes `20261208-180555-152924` (352), Sovereign Females `20261208-180849-248086` (103), Drakn Sisters `20261208-180926-822292` (240); zero hash mismatches. Sovereign Territories needed no recent update and had no local receipt. No receipt-history archaeology or ownership database is required. |
| Consumers/config | The WFP2.L1 ledger plus implemented slice records cover generators, launchers, source naming, templates, validation and shared photo-library callers. Slice 5 also updates the likeness read-only LoadImage inventory to protect `_custom` repo copies and scan nested workspace customs; it does not change library processing or authorize publication. Retain engine/template semantics, homes, photos and the brand collage; retire placement-only mappings and custom-kind routing. |
| Instrumentation | Existing loaders/generators/deploy print file/count/error evidence, but the coordinator lacks common phase timings, role-aware duplicate reporting and an aggregate failure result. These are WFP5 delivery gaps, not unfinished discovery. No performance gain has been measured. |

**Comparable baseline plan (WFP5):** for the selected manual coordinator,
record revision, source/config hashes, engine/workspace scope and counts;
time discovery/validation, art/video prompts, workflow generation and
per-workspace deploy separately. Compare the same fixture/source snapshot
and machine defaults for a no-op and one shared-piece edit, documenting warm
state and input changes. Do not run competing heavy library I/O or add a
watcher, manifest, locking or benchmarking subsystem. The requested pose
regeneration is functional evidence, not a before/after speed comparison.

**Slice 5 migration selected:** mirror all 242 current custom files under
`workflows/_custom/<Workspace>/<same relative path>`, preserve the 32 unmatched
versions under `_custom/_archive/legacy-stores/`, then retire old stores only
after verifying coverage. The user explicitly approved rewriting each
supported Save node's output directory, retaining its filename part, with a
verified workspace-local backup before changing the workspace copy.
Existing rendered files, graph inputs/seeds and generated masters are not
part of this migration. Custom pull uses workspace/path filters, no hero
parser; ST template pull stays separate, and its `--force` cannot replace
generated files. Exact preview matched the approved 242 paths and hashes.
Applied verification is recorded below after the run, not implied here.

### Slice 5 verified closeout

- Implemented one custom class in `tools/workflows/custom_workflows.py`;
  `comfy_workflows.py` shrank from 2,689 to 2,403 lines, plus the 153-line
  focused module. Removed the old custom indexes, naming/prefix helpers,
  conflict/prune/fork branches, launcher and Drakness pull opt-out. Updated
  help and art/video tutorials; no custom needs a generated-name parser.
- Applied the reviewed migration: 242 workspace/repo copies verified;
  32 unmatched legacy versions preserved byte-identically; all 102 old
  masters accounted for before removal. The tracked
  [migration receipt](../../../../workflows/_custom/_archive/legacy-stores/migration-receipt.json)
  records original hashes, exact coverage and workspace backup receipts.
  Custom backup run `20261208-222809-926270`: Sovereign Territories 4,
  Drakness 46, Angel Primes 127, Sovereign Females 1, Drakn Sisters 64;
  every receipt passed verification. Only Save directories changed.
- A real applied pull rerun reported 4/46/127/1/64 aligned, zero captures
  or removals; workspace/mirror bytes and all backup receipts were unchanged.
  Offline/planned workspaces were skipped, not treated as empty.
- Fixtures cover nested/lowercase/underscore-parent paths, arbitrary
  filenames, every supported Save node including subgraphs, named widgets,
  same names in different workspaces, no-write previews, mirror deletions,
  offline/path isolation, malformed JSON, case-only refusal, backup/write
  failures, protected empty folders and missing-only restore even in generated
  overwrite mode. Shared input-sync and read-only likeness inventories retain
  custom coverage without basename conflation.
- Regenerated all 8,916 art and 956 video prompts with the user's shortened
  relaxed-standing view description preserved. Qwen/FireRed: 68 updated,
  11,788 unchanged, zero created/missing; MiniMax: 956 unchanged. Subsequent
  generation previews are no-ops (11,856 image and 956 video workflows).
- Whole-workspace deploy preview selected only 68 generated prompt updates:
  Angel Primes 44, Drakn Sisters 20, Drakness 2, Sovereign Females 2;
  Sovereign Territories needed none. Applied with verified workspace-local
  run `20261208-223937-590028`. Comparing every updated graph against its
  exact backup proved all non-prompt/prefix content, including input and seed
  settings, unchanged. All 242 migrated custom hashes still match.
  Final `status --lint` reported zero stale, missing or install-only generated
  workflows in all five installed active workspaces and no lint findings.
  Aligned generated/custom counts respectively: Sovereign Territories 34/4,
  Drakness 494/46, Angel Primes 7,105/127, Sovereign Females 668/1,
  Drakn Sisters 4,318/64. Existing staged scenes remain staged.
- Validation: supported workflow selector's ten modules passed, including
  123 workflow and 187 generator tests; the directly affected likeness
  inventory suite passed 13 tests. Routine `bin\check.cmd` passed. Prompt
  regressions now test selected view/structure rather than editable prose.
  No dependency or schema changes, renders or Production-library writes.
- Integrated incoming library commits through `189b98c8df` without replacing
  their documentation or widening this slice into library processing.

**Next (WFP5, Slice 6):** role-aware duplicate/status reporting, one prompts
entry and one safe no-argument incremental refresh, including phase timings
and failure propagation; finish the already selected stage/class reduction.
Then reconcile WFP3's final contract text and WFP4 fixture/scaffolder residuals,
close the WFP6 migration ledger from actual evidence and perform WFP7 human
acceptance. Watchers, execution, art/template tuning and new data batches stay
deferred. This closes WFP2 and Slice 5, not the entire source-driven plan.

**Slice 6 first increment (December 8, verified):** `--dry-run` on
`refresh`, `refresh-group`, `refresh-firered` and `animate` is now read-only.
`gen_prompt.py`/`gen_animation.py` gained `--dry-run` through one shared
`write_prompt` helper that renders each prompt and lists only would-create/
would-update files plus a created/updated/unchanged summary; cleanup stays a
preview under dry-run. Real previews (Drakness, Drakness video, Female
FireRed, whole `sovereign-females` group) reported 0 created, 0 updated and
every prompt/workflow unchanged or aligned; zero of 10,000 prompt files
changed write time. The three emptied, untracked legacy store folders
(`_curated`, `_test`, `_shots`, zero files) were removed from disk. The
generator suite passed 188 tests including a new no-write regression.
At the start of the final Slice 6 increment, remaining items were
role-aware duplicate/status reporting, one prompts entry, one no-argument
incremental refresh, phase timings and failure propagation.

### Slice 6 implementation closeout (December 9)

The selected command surface is implemented: one combined `prompts` command;
one `refresh` coordinator with no-argument active-home coverage and optional
hero/group, engine, stage and workspace filters; `--dry-run` previews every
phase without writing; and `status` includes the former workspace/home
inventory, generated-workflow drift, role-aware duplicate reporting,
`--check` and backup-receipt verification. `--class` is retired in favor of
`--stage studio|scene`; the obsolete refresh, video-prompt, workspace-list
and backup-check launchers are removed. The coordinator reports per-phase
elapsed time and stops before later phases on failure. Workspace deployments
use existing backup receipts and are checked after apply.

**Validation:** the focused workflow, CLI and generator suites passed:
125 workflow tests, 18 CLI tests and 189 prompt-generation tests. The actual
`bin\refresh.cmd Drakness --stage studio --dry-run` launcher also completed
against two isolated fake active homes: prompt generation and Qwen/FireRed
make/deploy preview phases all exited 0, and the fixture roots and Git status
remained unchanged. This verifies CLI wiring, not an installed workspace.
The supported `cmd /c bin\validate.cmd --scope workflow --check` selector
passed all ten selected modules (396 tests total). No prompt generation,
workflow application, real workspace deployment, render or human acceptance
was performed in this increment.
The final preflight check also covers active homes that have not been
installed: the default selection reports and skips them, but explicitly
targeting an uninstalled workspace still fails. WFP5 implementation is
closed at the fixture/CLI gate. Installed behavior and visual/operational
acceptance remain WFP7.

### WFP3 source contract closeout (December 9)

The [naming and identity standard](../../../design/art-workflow-generation.md#naming-and-identity-standard-december-6)
is implemented. The source scan rejects invalid or duplicate stems, and the
validator rejects mismatched art IDs and invalid references. `poseSource`
records scaffolding provenance; animation `source.artCard` resolves art
description tokens under the same hero. Folder-only moves preserve these
references; a renamed stem must be updated in its consumers.

The reviewed migration converted 1,104 pose references and 956 animation
art references to stems, and put the 189 existing Qwen text selections on
their source assemblies instead of in `textGroups`. All 2,249 touched
assemblies matched the reviewed post-edit hashes; no creative content or
source paths changed. `templates.byStage` retains its workflow-stage keys
and existing template choices. Existing graphs are patched in place, not
rebuilt from a master.

The workflow selector passed all 10 modules (399 tests). Isolated validation
rejected missing references, a cross-hero video reference, a mismatched
art ID and an invalid mode. Read-only previews found all 956 video prompts,
190 brand/card art prompts and 190 matching Qwen graphs unchanged. The Earth
icon still has no image input, and Harmonize Ten Sisters still uses the
collage. Alpha pose scaffolding reported 1,102 planned and zero missing.
No generated outputs, installed workspaces or parallel Studies edits were
changed in this increment.

WFP4 is next: prove add/move/rename, source-aware scaffolders and preserved
inputs in disposable fixtures, without introducing a new routing table.
WFP6 migration review and WFP7 installed/human acceptance remain separate.

### WFP4 outfit proof without mapping (December 9)

User-selected proof (WFC3 first slice): add `1_Alpha/4_Outfits` variety
for Drakness and Angelica only, then review before expanding to the other
heroes. The outfits follow the Sovereign Females pattern
(`alpha-reference-human`). Each hero gets copies of the 17 non-celestial
Female base sources, including the source-preserving variants, plus new
wardrobe outfits: yoga set, silk robe, evening gown, slip dress,
leather-pants-and-corset top, Grecian gown, triangle and sarong bikinis,
silk-slip lingerie, a one-piece and a second-skin bodysuit. Pose variants
are scaffolded. The only per-hero change is `body: {{FIGURE_FRAME}}`,
which each hero's own Prime source already uses, in place of the Female
test-bed's generic `runway-lean` figure.

- Data: 58 base sources plus 184 scaffolded pose variants, split evenly
  between the two heroes. They use new family folders (`bikini`,
  `lingerie`, `one-piece`, `gowns`, `sets`, `robes`, `dresses`,
  `costumes`). No config, mapping or `workspaces.json` entry was added.
- Generation: `bin\prompts.cmd --art-only --stage alpha` created 105 prompts
  per hero and changed no existing prompts. `bin\make.cmd --create --apply`
  created 105 Qwen graphs per hero and left 20 unchanged. The graphs load
  `<Hero>_Qwen_Alpha_2_Bare_00001_.png`. Their SaveImage prefixes and
  workspace placements follow the family folder, for example
  `drakn-sisters/drakness/1_Alpha/4_Outfits/bikini/Sarong-Bikini-Crouch/...`.
  The deploy preview (`--dry-run`, not applied) showed 105 new and 40
  aligned per hero. Alpha pose scaffolding `--check` reported 1,264 planned
  and zero missing.
- Fixtures: a new test,
  `test_a_new_hero_and_outfit_family_need_no_config_and_a_move_changes_only_placement`,
  covers an unconfigured hero with a new family folder and a sibling
  subsection. It then moves the source to another family and checks that
  the prompt path stays the same while the prefix and placement follow the
  new folder. The Alpha pose scaffold test now asserts that variants stay
  in the source's family folder. `bin\validate.cmd --scope workflow --check`,
  `bin\check.cmd` and `git diff --check` passed.
- Finding (template/tag rationalization debt): pose-only pieces that embed
  `{{FOOTWEAR}}` or `{{SHEEN}}` fail on Alpha templates. These include most
  lingerie sets, `halter-bikini`, `triangle-bikini` and
  `one-piece-swimsuit`. The reason is that `gen_prompt.py` fills those
  slots only when the template has an underlayer or base-layer slot. The
  generator refuses the unresolved tokens visibly, so the proof uses
  token-free pieces instead. Generic fix candidate: resolve embedded slot
  tokens from the selected pieces. Owner: template/tag rationalization.
- Open follow-ups: reconcile the celestial pattern (Female uses
  `alpha-reference-human`, the sisters use `bare-human`) and the makeup
  delta (Female `soft-natural`, hero Prime `dewy-skin-no-makeup`). Expanding
  to the other 19 heroes and adding male Angel Prime outfits waits for
  review.
- Not deployed, rendered or committed.
  Later on December 9 the user approved deployment. Drakness's outfits went
  to both of her homes (`Drakness` and `Drakn Sisters`) and Angelica's to
  `Angel Primes`: 105 new per hero, placed in family folders such as
  `1_Alpha\4_Outfits\bikini\`. An immediate rerun reported 145 aligned and no
  changes. Nothing was rendered.

### FireRed simplification (December 9)

User direction: "I do want FireRed in the early phases, but there were
some variant FireRed things that were tests in later phases ... check on
each different aspect for FireRed and try to simplify where and when it's
necessary to keep." Also: "FireRed was producing better scenes."

Evidence: there were 2,990 repo FireRed graphs (Alpha 1,454, scene 1,302,
card 174, final 35, brand 16) and about 2,800 installed. Only 12 FireRed
renders were retained, all Angel Primes Alpha. A plain `refresh` makes
FireRed twins for every eligible Qwen prompt.

| Aspect | Decision |
| --- | --- |
| Alpha, with the Prime face-lock text | Keep |
| Scenes, with the `fx` paragraph | Keep. The `fxScenes` knob is removed, so `fx` always applies (all 1,342 FireRed scene graphs unchanged). |
| `envFirst` (Signature) | Keep |
| Final Look (36 simple sources, Polish input) | Keep; not a variant |
| Card and brand | Retired. The 190 graphs were built from the image-edit template for text-to-image prompts and never rendered. The phases were removed from config. |
| `ST0_FireRed_Text` | Retired (no consumer) |
| Female Denoise/Routing/Replace scene sources | Keep. They are part of the Female test-bed variant pattern (34 sources) and fixtures for the scene-replace tests, not FireRed one-offs. |

Applied with approval: the config and code change; `git rm` of the 190
graphs and the template; and a workspace deploy that removed the 16
installed brand copies from `Sovereign Territories`, with a backup at
`.sovereign\workflow-backups\20261209-125642-573838`. A rerun preview was
empty. The workflow selector passed. FireRed make previews created nothing
for card or brand. The 12 renders are untouched; the user will review them
separately.

### Template-driven denoise (December 9)

User question: how does a card's `"denoise": "~0.5-0.7"` become the
workflow value? Hair showed 0.80 in ComfyUI and `~0.5-0.7` showed 0.90.
Old values had been written when workflows were created, and a hidden
`golden` rule supplied others, so editing a card changed nothing.

Selected rule, now in the
[workflow runbook](../../../../workflows/README.md#denoise-defaults):

- The template's `Denoise ~lo-hi.` line is the stage default.
- A card's optional `denoise` overrides it.
- A missing line means 0.9 (`workspaces.json` `denoise.default`).
- The workflow value is the high end of the range.
- `make` and deploy carry the value into existing graphs and workspace
  copies. Inputs and `zz_` customs are kept.
- Prime cards carry `~1.0`. Edit stays at 1.0, the dragon templates
  (text-to-image intent) say `~1.0`, and footwear is `~0.7-0.9`.
- `golden` and `denoise_hint` are retired. About 7,400 stale card values were
  removed; 801 real overrides and 287 Prime `~1.0` overrides remain.

Evidence:

- 1,044 prompts were regenerated, with Denoise header changes only.
- Repo graphs had 224 denoise changes (diff against `HEAD`). The approval
  preview named only the 136 Alpha Outfits (68 Qwen, 68 FireRed; 1.0 to
  0.9). It missed 87 graphs whose old value already differed from the
  selection: 67 Edit graphs (66 Deluxe Seated/Side plus Female Enhance
  Basic; 0.9 to 1.0, matching edit=1.0) and 20 Barefoot/Heels (0.7 to
  0.9, matching footwear=0.9). The remaining one was unapproved: the card cleanup
  removed `"denoise": "1.0"` from all 16 brand cards. The brand templates
  had no Denoise line, so the image-edit Harmonize Ten Sisters fell to
  the 0.9 default; the 15 text-to-image brand graphs stayed at 1. Fixed by
  adding `Denoise ~1.0.` to the six brand templates and regenerating:
  repo and installed Harmonize are back at 1.0, the rerun preview is
  aligned. Make created 210 FireRed outfit graphs and updated 757.
- Deploy created 105 new per outfit home and changed denoise on 244 copies,
  plus the installed Harmonize copy in the brand fix above.
- Focused suites passed (325 tests) and `check.cmd` passed.
- Defect found and fixed: 17 Sovereign Females copies store
  `widgets_values_named` in alphabetical order, so deploy wrote denoise into
  the negative-prompt or flag slot. `set_denoise` now finds the slot only
  when names and values agree, or by a unique matching value. The 17 copies
  were rebuilt from their named values in repo slot order; a rerun of
  `deploy --all` reports everything aligned. A regression test covers it.
- Deploy overwrote hand-tuned denoise in generated copies, as approved.
  Drakness's Bare Figure went from 0.8 to 0.9; set a card override if 0.8
  was intended.
- Debt: `scaffold_hero_core.alpha_chain` still creates Barefoot/Heels cards
  with `pose-female-human.txt`, whereas the repo uses
  `footwear-preserve-reference-human.txt`. Owner: template/tag
  rationalization.

### 1_Alpha pose-group folders (December 9)

User direction: like `celestial/core` and `celestial/plate`, each 1_Alpha
outfit or variant gets its own folder. A phase's primary group may stay at
the phase root. Applied with the user's approved defaults.

- An audit found 21 mixed folders, all in Sovereign Females (Female),
  Drakness and Angelica; the other 21 angels already conformed. 302 source
  files moved: `1_Prime/custom`, `2_Bare/covered-figure`,
  `3_Footwear/{barefoot,heels}/prime`,
  `4_Outfits/source/{apose,three-quarter,grounded,relaxed}`, one folder per
  outfit under each family, and `celestial/covered/hair-touch`. Variants of
  a variant (for example `source-fabric-and-colors`) get sibling folders.
- `silk-crouch` stays with silk in `sets/silk`: the scaffolder reuses it as
  silk's crouch. Its `silk-crouch-{3qg,3qr,a}` cards duplicate
  `silk-{3qg,3qr,a}` (same components and template); deleting those 9 cards
  awaits a user decision.
- Prompt names, prompt files and workflow names are unchanged (prompt
  regeneration reported 0 updates). `make` updated only the output prefix of
  614 graphs; `deploy --all --apply` moved 814 installed copies into the new
  folders, keeping input selections, with 0 removed. A rerun reports every
  workspace aligned.
- Guard: `validate_data.check_alpha_groups` rejects a 1_Alpha folder that
  holds several pose groups, with an isolated mutation case. Generator tests
  now locate Female Alpha fixtures by filename instead of hard-coded
  folders. The rule is recorded in the
  [art-data reference](../../../../data/art/README.md).
- Rollout note: when outfits roll out to other heroes, the outfit scaffold
  must write per-outfit folders. The user may add several outfits per family
  in 1_Alpha to see outfits in several poses early.

### 1_Alpha library outfit catalog (December 9)

User selections: test heroes only (Female, Drakness, Angelica), every unused
female library piece, full pose variants, default footwear by family, and
new boots, flats and sandals footwear studies. The user copies and adjusts
cards from here; the batch is a starting catalog, not a curated set.

- 437 base outfit cards were cloned from each hero's own `outfit-yoga` card,
  with only `wearing`, `legs_feet`, `artId` and `notes` changed. They come
  from `wardrobe/{clothing,swimwear}`, excluding `trunks`, `base`,
  male-tagged pieces and pieces the hero already wears, with one folder per
  outfit. The scaffolder added the `-3qr`, `-3qg` and `-crouch` variants:
  1,738 new cards in total.
- Footwear defaults: heels (`simple-stiletto`) for gowns, dresses, sets and
  tops; barefoot for robes, lingerie, bikini, one-piece and backless; flats
  (`canvas-sneakers`) for athletic; boots (`ankle-boots`) for costumes.
- New `3_Footwear/{boots,flats,sandals}` studies copy each hero's heels
  study with `knee-high-boots`, `ballet-flats` or `strappy-flat-sandals`.
  `art_layout.FOOTWEAR_KINDS` now covers all five kinds.
- Name rules: a stem shared by two library pieces gets its family prefix
  (`sets-` and `athletic-leggings-and-crop-top`). The library
  `triangle-bikini` becomes `string-bikini` because Drakness and Angelica
  already have a `triangle-bikini` card.
- 23 pose-only swimwear pieces embed `{{FOOTWEAR}}` and `{{SHEEN}}`, which
  the generator fills only at the pose stage. Their 276 cards now name
  `components.footwear` (the same shoe as `legs_feet`) and
  `components.sheen` (`finishes/satin`), so the shoe appears in both the
  Wearing and Footwear lines. Changing the generator to resolve these at
  alpha remains an open option.
- Results: prompt generation created 1,747 prompts over two runs and updated
  none; no prompt has an unresolved token. `make --create` built 3,496 workflows
  and `deploy --all --apply` installed them; a rerun reports every workspace
  aligned. The validator, `check.cmd`, workflow tests (130) and generator
  tests (200) pass. Nothing was rendered.

### Refresh speed (December 9)

Measured on full `bin\refresh.cmd` runs on this machine. Before: 24.5
minutes, of which 15.4 were post-checks, including scopes deploy had not
touched. Each workflow command also rescanned every source 4 times and rebuilt
the hero list about 1,860 times. Two fixes (commit `351ac917ed`): refresh
skips the post-check of any workspace/engine scope whose deploy reported
`deploy changes: 0` (an unknown report still checks), and each
`comfy_workflows.py` command caches its source scan and hero list. A
no-change refresh now takes 8.6 minutes: prompts 3.0, make 0.9, deploy 4.4,
checks 0. One check went from about 46 to 13 seconds.

Open options, measured cost first; none is scheduled:

- **Prompts (3 minutes).** Every card is re-rendered to find the few that
  changed. Skipping unchanged sources needs per-prompt dependency records
  (the source, assemblies, templates and settings actually read), so that
  moves and re-references stay correct. Defaults built into code are the
  stale-hit risk. Medium effort; build only if 3 minutes is a real burden.
- **Deploy in large workspaces (about 1 minute for Angel Primes, Qwen).**
  It reads and compares all 5,700+ installed files. Comparing only files
  whose repo graph changed in this run, or file size and modification time
  first, would cut most of that. Medium effort.
- **One deploy per workspace.** Refresh runs deploy three times per scope,
  one per engine, and each run repeats the install scan. Running one
  deploy for all engines would save the repeated scans. Small-to-medium
  effort; per-engine labels and timings must be kept.
- **Already available:** `bin\refresh.cmd HERO|GROUP`, `--stage` and
  `--engine` narrow every phase. `bin\refresh.cmd Drakness --stage alpha`
  takes about 1.4 minutes (preview measured).

## Tasks

- [x] **P1 either** WFP0 Organize animation source assemblies before the
  unified pipeline implementation. Inventory every source, its intended
  phase/family, current outputs, explicit references, scaffold/test consumers
  and case-insensitive collisions. Review a one-to-one move manifest,
  ambiguous classifications, exact affected consumers and rollback; then
  move tracked source files without changing curated content or IDs and
  update directly dependent paths. Verify recursive discovery, source and
  reference coverage, prompt/graph input and prefix comparisons; run
  `cmd /c bin\check.cmd` and focused tests, including isolated validation
  if schema/validator behavior changes. Update directly related current
  documentation after the moves. **Gate:** review the exact move map before
  applying; no workspace publication or rendered-output cleanup follows.
  - Progress, 2026-12-04: the user approved the layout and naming in Q&A.
    All 956 cards were moved and renamed, prompts regenerated and repo
    MiniMax workflows renamed; only their prefixes changed. The source and
    policy change was committed and pushed in `908850a07`; the orphan-backup
    support and regenerated custom Edit prompts/workflows followed in
    `64fada494` and `7a77ef668`. Art and video prompts and workflow types
    were regenerated, then patch-deployed to the four active workspaces.
    Deployment backup runs: Drakn Sisters `20261204-162910-316401`
    (260 verified), Drakness `20261204-163038-475514` (26 verified), Angel
    Primes `20261204-163051-417837` (574 verified), Sovereign Females
    `20261204-163337-647375` (27 verified). The rule is in the
    [design](../../../design/art-workflow-generation.md#selected-layout-and-naming-implemented-locally-2026-12-04).
    Human acceptance, December 7: the user reviewed and accepted the
    source-move, workspace-placement and render-prefix behavior in ComfyUI.
    No renders were run; this closes WFP0's workflow-behavior review only.
- [x] **P1 either** WFP1 Review the proposed design with the user. Work out
  how to deliver the selected source-folder authority and flat generated
  storage, including prompt migration and stable names, source-reference
  and rename handling, manifest ownership/adoption, manual edits, unattended
  trigger and allowed workspace scope. Review source-subtree selections,
  identical relative paths across homes and selected-root move handling.
  Specify the shared image/video output-prefix and subsection behavior and
  review expected differences. **Gate:**
  explicit design/implementation selection; this documentation is not
  implementation approval.
  - Progress, 2026-12-04: the video slice is decided and implemented
    alongside WFP0. The card folder and file name now decide the video
    prompt and workflow name, and the SaveVideo prefix uses the image
    subsection rule. Art naming, flat storage, manifests and workspace
    routing remain open.
  - Closed, 2026-12-06: the user approved the consolidated design review and
    requested a sample representation document. The
    [selected design](../../../design/art-workflow-generation.md#selected-decisions-december-6-2026)
    and [examples](../../../design/art-workflow-generation-examples.md) record
    the selections, concrete current/target paths, preview shape and
    simplicity check. This is design acceptance only, not WFP3 implementation,
    migration, workspace adoption/publication or WFP0 visual acceptance.
- [x] **P1 ai** WFP2 Inventory the actual source/output and consumer graph,
  current nested prompt paths, flat repo graphs, case/name collisions,
  references, manual exceptions and active engine/home routes. Identify
  placement-only branches versus stage, input, video, flow, final and
  reference consumers; identify per-file discovery or routing setup that can
  be eliminated and trace stage-specific and on-request exceptions.
  Identify placement-only configuration entries/files, their consumers and
  which shared settings must remain; establish instrumentation gaps and a
  safe comparable baseline measurement plan.
  Complete the remaining video/flow/retained/manual
  collision and per-workspace inventories, including exact adoption
  candidates and incomplete reference coverage. Produce a read-only
  migration/compatibility proposal; preserve character and assembly wording.
  Absorbs manual P19's workspace inventory and old-to-new collision map.
  - Progress, 2026-12-06: bounded read-only inventory completed at
    `df24ac3d08`; see the
    [closeout and inventory](#december-6-wfp1-closeout-and-wfp2-inventory).
    Filesystem/path-limit checks, receipt-history ownership,
    unavailable/other-machine inventories, retained/shared/manual bindings
    and current flow/semantic coverage remain open. Historical name continuity
    is not a gate for the new standard. No workspace writes occurred.
    December 7 scope decision: trace every file dependency affecting generated
    content, including nested art-piece and animation action chains, but not
    the user-selected ComfyUI input image. The read-only data validator ran on
    the moved-source test tree and reported eight folder-path errors, all from
    `card_dirs` requiring exact phase/family equality; it reported no dangling
    references. The user selected the semantic phase/family path as a required
    prefix with extra literal source directories allowed below it. Carry this
    into WFP3's contract and WFP4's validator/scaffolder fixtures; do not add
    folder-name mappings. December 7 (user-approved early slice): the data
    validator now enforces the prefix and rejects phase-style (`<n>_Name`)
    extra folders; isolated mutation validation passed 56/56. Scaffolders
    remain WFP4.
    A separate no-write loader pass then resolved all 2,631 reusable art
    pieces, 8,916 art-card token sets and 956 animation dependency graphs
    (including source art-card tokens and nested actions) with zero resolution
    failures. This checks current references in memory; it did not write
    prompts, render, or close the remaining WFP2 inventories above.
  - [x] WFP2.L1 Launcher and consumer simplification review (added
    December 7; all eight groups decided December 7): record every workflow launcher, `comfy_workflows`
    subcommand, finals action, workflow/generator module and
    `workspaces.json` key with its role, category, evidence and a preliminary
    keep/fold/retire/move recommendation; decide in small user groups. The
    read-only table is in
    [the launcher and consumer review](#wfp2l1-launcher-and-consumer-simplification-review-december-7);
    it also carries WFP3.C1 and the WFP5 command folds. Approved removals are
    implemented by WFP3/WFP4/WFP5, not by this inventory.
  - **WFP2.L2 implementation transfer to WFP5 (complete December 9):** Implement the approved WFP2.L1 retirements in small,
    separately tested commits (each needs implementation approval):
    R1 pure removals with no behavior change for kept commands: `finals`,
    the reference pilot, `inputs`/`denoise`/`sync_inputs`, `backdrop`,     the two
    generator migrations, obsolete launcher forwarders (one `refresh` remains),
    audit forwarders, `stageFolders` and the dead `layouts` branch, updating
    menu, help, `test_cli_surface.py`, runbooks and skills together;
    R2 fold tidy/cleanup/setup into `deploy` reconciliation and `list` into
    `status` (role-aware duplicates); R3 is WFP5's single incremental
    `refresh`. Measure `comfy_workflows.py` size before and after.
    Progress: R1a (December 7) retired the `identity-audit`,
    `negation-audit`, `style-audit` and `codex-drift` forwarders; use
    `audit NAME` (menu S now calls `audit style`). R1b (December 7) retired
    `backdrop` (launcher, tool, tests, pre-commit hook, menu K) and the
    `migrate_hairstyle_component.py`/`patch_hero_negatives.py` migrations.
    Side fix (December 7, user-selected): `audit codex --check` reported 22
    sister bust/hips/hair differences because the hand-tuned identity JSON
    changed on Nov 30. Copied art-identity text is now informational (reported,
    never fails `--check`); roster/card facts still fail. Syncing the codex
    pages with identity data is deferred to a separate future plan, not WFP.
    R1c (December 7) retired `update` (use `make [--group G] [--dry-run]`),
    `publish`, `deploy-group`, `deploy-curated`, `deploy-shots`,
    `deploy-templates`, `pull-shots`, `pull-templates` and pull
    `--include-legacy`; `deploy`, `pull` and `make` keep the
    `HERO [STAGE]` shorthand and pass other options through.
    R1d-finals (December 7) retired `finals` (launcher, command, `finals.py`,
    its tests, `make` replay of final seeds, `pull`/`setup`/`status` finals
    steps, `--include finals`/`--only finals`) and the `todo_report` card
    tables. Leftover `zz_Candidates`/`zz_Final` workspace folders are never
    indexed (73 Angel Primes candidates remain untouched).
    `comfy_workflows.py` 3,595 -> 3,057 lines. The `finals-record` schema
    and its `validate_data` check were then removed (user-approved).
    Residual: `likeness_library/rendering.py` still reads the absent
    `workflows/_candidates` (likeness owner).
    R1d-inputs (December 7, user-selected narrow scope) retired `denoise`
    (launcher, command, `denoise_plan`, `get_denoise`), `inputs`
    `status`/`pull`/`fix`, the `setup` inputs-pull step and the
    `sync_inputs` step in `refresh`/`refresh-firered`. Kept for the photo
    library: `inputs set`/`reset`/`photos`, `repoint_photos` (called by
    `likeness.py`), `sync_inputs.py`/`sync-inputs.cmd` (`library_sync`
    step 8). `reset` still stops on a workspace pick that `workspaces.json`
    lacks and now points to `inputs set`; `make --create` still applies the
    template denoise. `comfy_workflows.py` 3,057 -> 2,898 lines.
    R1e (December 7, user-selected) moved the 13 hand-frozen Female prompts
    unchanged to `prompts/_reference/sovereign-females/Female/` (references
    to liked seeds and images; generation ignores them), kept the legacy
    Prime workflow as curated `zz_Curated_Female_Qwen_Alpha_1_Prime_XPose`,
    renamed `female-alpha-prime-audition.json` to `female-alpha-prime.json`
    and deleted `reference_prompt_bindings.py` with its reserved-name uses.
    It retired the reference pilot (`render-reference`, `render-gallery`,
    five modules and tests, the request schema, menu F/D/O/E, hook and the
    `comfyui-rendering` skill) and created the holding
    [execution plan](../superseded-prompts/2026-12-07-comfyui-execution.md), which takes WFP8.
    `comfy_workflows.py` 2,898 -> 2,893 lines (the pilot lived in its own
    modules). 137 other `0_Edit` `-audition` sources (9 Female, 88
    angel-primes, 40 drakn-sisters) carry the same band-aid suffix; no plain
    twin exists. Decided December 7: rename them in R2, so deploy
    reconciliation removes the stale `_Audition` workflows in the same pass.
    Genuine variants (denoise/preserve/routing/replace, footwear
    `prime-audition`) keep their names.
    R1f (December 7) removed the unread `stageFolders` key and the dead
    `layouts` stage-first branch in `workspace_subdir`; R1 is complete.
    `comfy_workflows.py` 2,893 -> 2,891 lines.
    R2 step 1 (December 7, user-approved) folded `setup`, `tidy` and
    `cleanup` into `deploy`. A filtered deploy now moves misplaced generated
    files to their source folder, curated/test files to `zz_Curated`/`zz_Test`,
    backs up and removes stale generated files no source defines (in scope,
    not hand-made, not at the root) and prunes only folders it emptied.
    `deploy --all` with no other filter reconciles a whole workspace: only
    the sets (curated, shots) it is home for, its templates, and removal of
    copies of other sets once every home holds an identical one. A file whose
    source folder is unknown is never moved. Retired: `setup-workspace.cmd`,
    `tidy.cmd`, `cleanup.cmd`, their commands and the migration flags
    `--loose`, `--prefix-map`, `--retire-planned-home` and `--orphans`; menu 3
    is now whole-workspace reconcile. `comfy_workflows.py` 2,891 -> 2,678
    lines. R2's `list`/`workspaces` information is folded into `status`,
    with duplicate-role reporting and `--check`. The December 8
    naming decision expanded the earlier 137-source suffix cleanup to all
    217 marked sources; the repository renames and direct-reference rewrites
    are applied, with regeneration and whole-workspace reconciliation still
    pending.
    Follow-up (December 8, user-selected): removed the `legacy` workspace
    flag (Drakness got whole-file replacement, which would have overwritten
    65 input/seed picks) and `deploy --mode patch`, now identical to the
    default. Every workspace follows one rule: patch prompts in place, keep
    inputs and seeds, remove generated files no source defines. Applied
    whole-workspace reconcile to Angel Primes, Sovereign Females, Drakn
    Sisters, Sovereign Territories and Drakness (`--mode new`).
    Letter-case fix (December 8): Windows keeps an existing file's case on
    overwrite, so 671 repo workflows kept pre-rename lowercase names
    (`Head_chin_up` vs source `Head_Chin_Up`). Without an exact source
    match they deployed to workspace roots. Renamed them with `git mv`;
    a repo test now fails on any case-only mismatch. `write_wf` takes the
    new case, and deploy moves an old-case copy to its source folder and
    name while keeping its contents (679 root files across four workspaces).
  - **WFP2.L3 implementation transfer to WFP5 (step 6 complete December 9):** Implement the [December 8 step-back
    decisions](#december-8-step-back-review) in small, separately tested
    and pushed commits; any workspace write is previewed and approved
    first. Order: (1) housekeeping (`.sync`, docstring, staged wording,
    `_archive`/`handcrafted`); (2) F untrack generated workflows (done,
        then reverted and deferred; see F); (3) FireRed into the set folders; (4) C
    config retirements and naming rules, then D `inputs set` reduction;
    (5) A+B custom class, pull and `zz_` migration; (6) E `status`
    folds, one `prompts`, single `refresh` (R3), `--stage` (complete; see
    Slice 6); (7) close the
    217-source name reset with regenerated outputs and reviewed
    whole-workspace reconciliation; (8) WFP3 contract text,
    then WFP7 acceptance. Goal check before each slice: it must remove a
    mapping, kind or special case from source -> prompt -> workflow ->
    deploy/pull, or it goes to its owning plan or a handoff instead.
- [x] **P1 ai** WFP3 After design approval, specify the source/path and
  identity contract and update schema/validation before code. Establish
  canonical source/generated names, reference checks and semantic stage/input
  rules; preserving historical names is not required. Remove
  duplicated path inference only after dependent behavior is accounted for.
  Apply the December 6 naming and identity standard (filename stem is
  identity; one-time source renames; phase-numbered names; stem references;
  folder-driven first-shot/face-lock/input semantics; phase-driven engine
  availability; retained subsection prefixes). Require card-derived
  phase/family directories as a path prefix while allowing extra literal
  source directories below them. Confirm its listed defaults, then test
  normalized and new families without per-file mapping changes. Contract
  and reference cutover complete; see the [closeout](#wfp3-source-contract-closeout-december-9).
  Additional add/move/rename and scaffolder fixtures remain in WFP4.
- [x] **P1 ai** WFP4 Implement and fixture-test source-derived placement and
  flat generation, including add, move, proven and ambiguous rename, shared
  component changes, collision/refusal, stable generated paths and preservation
  of graph input behavior and the common image/video prefix rules. Implement
  the approved inventory, collision-aware classification and recoverable per-workspace
  managed update/move transactions; hold ambiguous files and external edits.
  Cover Qwen, FireRed, MiniMax/video, alternate flows, overlapping selections,
  new heroes and the same relative path across multiple homes. Keep manual and
  protected files intact. Enforce the semantic path prefix while accepting
  extra source-owned suffix directories (validator done December 7); update
  source-based scaffolders such as `scaffold_alpha_poses` to preserve them. Add the design's
  phase timings, console progress, correlated diagnostics and per-home outcomes
  as each slice is implemented.
  Run focused regressions and, for schema/validator changes, the required
  isolated validation.
  December 8 re-scope (user-selected): no separate transaction, ownership
  or locking system; rely on deploy's preview, backup-before-change and
  idempotent rerun, and keep the fixtures listed above.
  December 9 progress: real outfit additions and the new-hero and move
  fixtures are verified; see the
  [outfit proof](#wfp4-outfit-proof-without-mapping-december-9). The
  scaffolder now preserves source family folders.
  December 9 closeout: every listed case maps to a synthetic structural
  fixture in `tools/workflows/test_comfy_workflows.py`,
  `test_cli_surface.py` or `tools/generators/test_source_naming.py`. These
  cover add, new hero, move, stale-name retirement with backup, case-only
  rename, unknown or ambiguous sources, collisions, stable paths, kept
  inputs, MiniMax, alternate flows and home routing. New fixtures close the
  remaining gaps:
  `test_a_source_move_then_rename_reaches_every_home_at_the_same_relative_path`
  (two homes, kept picks, a rename is retire plus create with a backup, then
  an idle rerun); the `make` denoise test now also proves that a
  shared-piece text change patches the existing graph in place while
  keeping its input and identity; and
  `test_refresh_reports_each_phase_and_the_whole_run_with_elapsed_time`.
  The tests assert structure, not data or template wording. WFP2.L1
  leftovers: gen_prompt's unused positional single-card form is removed.
  The `--stage` folder alias stays, because `stages.json` classes are
  listed by folder name. The `pose-*-human` default view is live: 611
  cards rely on it, so it moves to template/tag rationalization.
  Workflow tests passed 131/131, CLI surface tests 21/21, and
  `bin\check.cmd` passed.
- [x] **P1 ai** WFP5 Implement the approved manual coordinated
  preview/apply/check, visible failures, incomplete-write refusal and safe
  backup/rerun recovery. No watcher, restart catch-up, locking or ownership
  database is in this closeout (December 8 re-scope). No additional per-file
  setup for ordinary valid supported assemblies. Remove verified obsolete placement
  branches, entries and files without deleting unrelated live settings; close
  the removal ledger and update supported launcher help and runbooks. Test
  visible progress, partial failure, timing and read-only preview behavior.
  Absorbs manual P9 (tutorials, template references, help and downstream
  input roles; confirm old alternate Prime-B work is obsolete without
  silently replacing input picks) and finals 6.3b/6.5: propose folding
  `tidy`, `finals sort` and `finals reclassify` into one `tidy`, `list`
  into `status`, `--class` into `--stage scene|studio`, and removing
  forwarders that are no longer typed. Command removals need user approval.
  WFP2.L1 G1 (selected December 7) fixes the launcher end state: a single
  `refresh` whose no-argument run covers all active workspaces incrementally
  and stops on conflicts; see the
  [review](#wfp2l1-launcher-and-consumer-simplification-review-december-7).
  December 8 re-scope (user-selected): WFP5 is that manual `refresh`
  coordinator plus the obsolete-item removals; the opt-in watcher chosen
  at WFP1 as the final target becomes a holding item needing separate
  enablement, with no restart catch-up or locking work until then.
  Complete December 9 at the fixture/CLI gate; no workspace apply or
  installed/human acceptance is implied. Remaining acceptance belongs to
  WFP7.
- [x] **P1 either** WFP6 Review the one-time prompt-storage migration and
  exact workspace reconciliation, bootstrap adoption evidence, collisions,
  source references, backup receipts and rollback. Inventory Angel Primes
  first, then each additional affected workspace. Preview the 80 Angel Primes
  `NeutralBase` orphans and stale repo copies separately; retain both
  Angelica exceptions. Absorbs manual P19's per-workspace conflicts,
  WFR1's Sovereign Females publication residual, WFA1's legacy generated
  Prime prompt compatibility transition, and finals I3: the two old
  installed-only Drakness `X_Pose` MiniMax videos (retired recoverably with
  user approval; see progress below) and Sovereign Dawn sample workflows with
  missing inputs. **Gate:** explicit scope and apply approval; no
  unreviewed orphan deletion or workspace writes.
  - Progress, 2026-12-04: the approved old MiniMax video cleanup retired 985
    workflows from the four active workspaces with workspace-local backups.
    Verified runs: Drakn Sisters `20261204-165008-706849` (325), Drakness
    `20261204-165114-134491` (37), Angel Primes `20261204-165122-691189`
    (550), Sovereign Females `20261204-165317-739376` (73). A post-cleanup
    preview found no remaining managed video orphans in the selected scope.
    The install-only `Female_MiniMax_Video_Prime_Custom_Example.json` was
    deliberately preserved; top-level, `zz_` and Angelica `Alpha_2_Bare`
    files were not selected. Video status is zero stale/zero missing in all
    four workspaces. Other install-only workflows remain outside this cleanup:
    40 in Drakn Sisters, 92 in Angel Primes, and five in Sovereign Females
    (four `NeutralBase` Qwen workflows plus the preserved custom video
    example); Drakness retains four legacy `NeutralBase` Qwen workflows.
    These are reported by status as keep/pull-as-curated or old hand-made
    legacy items. This does not complete the other WFP6 migration items or
    user visual acceptance; no renders were run.
  - Closeout, 2026-12-09 (user approved closing it on this evidence).
    Read-only `status -w WS -v` of all five active workspaces: Angel Primes
    8,459, Drakn Sisters 5,672, Drakness 1,848, Sovereign Females 1,876 and
    Sovereign Territories 18 aligned, all with 0 stale, 0 missing and 0
    install-only. No `NeutralBase` workflow remains in any install. The
    removed ones are in workspace backups (Angel Primes 90, Drakn Sisters 80,
    Drakness 8, Sovereign Females 10, before the prune below). All 16,538 repo
    generated workflows map to a source.
    - Retained by design:
      - three same-basename pairs, each a generated workflow plus its `zz_`
        shot (the two Angelica exceptions and one Drakness pair, in both
        Drakness homes);
      - `zz_` customs: 127, 64, 46, 1 and 4;
      - staged scenes: 92, 20 and 2.
    - Sovereign Dawn: its 174 repo workflows were never installed, and the
      install folder is empty, so there is nothing to clean.
    - Inputs not found (`bin\sync-inputs.cmd` preview): images from earlier,
      unrendered stages, plus the ComfyUI sample images in the `ST*` stage
      templates. These belong to WFI1 and rendering.
    - New launcher `bin\prune-backups.cmd` (`tools/workflows/prune_backups.py`):
      a preview by default that deletes whole workspace-local backup runs
      older than `--keep-days` (7), always keeps each workspace's newest run
      and non-run folders, and never touches live workflows. Covered by
      `PruneBackupTests`.
    - The user chose to keep the last 7 days. The apply deleted 201 runs
      (1.05 GiB) and kept 9 runs per workspace (2 for Sovereign Territories).
      A re-preview found 0 to delete, and Drakness `status --check` was
      clean afterwards.
- WFP7 Workspace acceptance: **transferred December 10** unchanged to BS0
  in the active [art base sets plan](2026-12-10-art-base-sets.md). Transfer
  is not completion; the acceptance remains open there.
- WFP8 On-demand rendering: **transferred December 7** unchanged, with its
  consolidated reference-rendering requirements, to EX1 in the holding
  [ComfyUI execution plan](../superseded-prompts/2026-12-07-comfyui-execution.md). Execution is
  a separate capability over deployed workflows, not part of this plan.
- WFI1 Hero input photos: **transferred December 10** unchanged to BS0b in
  the [art base sets plan](2026-12-10-art-base-sets.md); its gate is
  now BS0 and the library stream's selections. Transfer is not completion.
- WFC1 Edit-series tuning and shared face policy: **transferred December 10**
  to BS2d in the [art base sets plan](2026-12-10-art-base-sets.md),
  because the Edit recipes now live in base sets.
- WFC2 Schema-aware JSON editor: **transferred December 10** to AT6 in the
  holding [art open topics](../../2026-12-10-art-open-topics.md).
- WFC3 Alpha `4_Outfits` rollout per hero: **superseded December 10** by
  base-set full catalogs (BS2a and BS5a). The Drakness and Angelica proof
  stays deployed (see the
  [outfit proof](#wfp4-outfit-proof-without-mapping-december-9)).

**Dependencies:** WFP0 -> WFP1 -> WFP2 -> WFP3 -> WFP4 -> WFP5 -> WFP6 -> WFP7
-> WFI1 (WFP8 moved to the execution plan).
WFP2's evidence may refine WFP1 before implementation. Apply and human
acceptance remain separate gates even if development is selected later.

## December 10 closeout

The user closed this plan on December 10 when the workflow stream moved to
the [art base sets plan](2026-12-10-art-base-sets.md): "close out the
source-driven-art-pipeline.md work now since we're branching off to the base
sets work". WFP0-WFP6 are closed with the evidence below; WFP7 and WFP8
were transferred, not completed. Dispositions of the open tasks are in
the [task list](#tasks); the prose follow-ups went as follows.

| Follow-up (section) | Disposition |
| --- | --- |
| Embedded `{{FOOTWEAR}}`/`{{SHEEN}}` at Alpha (WFP4 outfit proof, library catalog) | AT1 in [art open topics](../../2026-12-10-art-open-topics.md) |
| `pose-*-human` default view (WFP5 progress) | AT2 |
| Celestial pattern and makeup deltas (WFP4 outfit proof) | BS2a |
| Outfits for the other 19 heroes and male Angel Prime outfits (WFP4 outfit proof); per-outfit 1_Alpha folders on rollout (1_Alpha pose-group folders) | BS2a and BS5a (added December 10 by the closeout validation) |
| Nine duplicate `silk-crouch` cards (1_Alpha pose-group folders) | AT3 |
| Drakness Bare Figure 0.8 vs 0.9 (template-driven denoise) | AT4 |
| `scaffold_hero_core.alpha_chain` footwear template (template-driven denoise) | BS2c |
| 12 FireRed renders and 73 Angel Primes `zz_Candidates` (FireRed simplification, WFP5) | AT5 |
| Generated workflows leave git (decision F, December 8) | AT7 |
| Opt-in watcher (WFP5 December 8 re-scope) | AT8 |
| Codex page sync (WFP5 R1a-R1c) | AT9 |
| Refresh-speed options | BS4a |
| `likeness_library/rendering.py` reads the absent `workflows/_candidates` | Stays with the likeness owner; no library-stream plan records it yet (flagged to the user December 10) |
| Earlier WFP2 inventory leftovers (filesystem/path limits, receipt history, other-machine inventories) | Superseded: the delivered refresh scans sources and keeps workspace-local backups |
| December 8 footwear template "not yet deployed" | Resolved by later full refreshes |

## December 6 WFP1 closeout and WFP2 inventory

Git was clean at `df24ac3d08` on `work/sandbox-rebase-acceptance`;
`git fetch` followed by divergence check showed `0 0`. WFP1's eight
decisions were discussed in structured topic forms and a final consolidated
sign-off. The user approved the design with the additional requirement for
the [sample representation](../../../design/art-workflow-generation-examples.md).
It includes actual paired art/video paths, desired paths, rename/cleanup
examples and the two individually verified protected Angelica files.

The [design selections](../../../design/art-workflow-generation.md#selected-decisions-december-6-2026)
are canonical. The later flat-prompt choice supersedes the intermediate
request to keep nested prompt directories: the user selected a one-time
reviewed migration to avoid remembering old family directories. No legacy
filename mapping, historical reference aliases or expensive rename inference
is selected. Generated artifacts are disposable within a proven complete
generation scope; deployed unknown/manual files are not.

### Review evidence disposition

| Required item | Reviewed evidence / remaining implementation gate |
| --- | --- |
| 1. Scope/common layout | Group versus character examples show identical source-relative paths; selectors only limit scope. Flat intermediates stay independent of source families. |
| 2. Prompt migration | Current nested art/video prompts and real naming counterexample reviewed; one-time flat migration selected, exact map/reference/rollback approval deferred to WFP6. |
| 3. Moves/renames | Superseded December 6: filename stem is identity; folder moves keep it; a rename is a new identity that rewrites references; unknown deployed candidates retained. |
| 4. Automation | Manual coordinator first, opt-in watcher later, startup catch-up and full dependency scans; no activation today. |
| 5. Removal | Concrete placement-only branches and configuration candidate identified below; semantic consumers retained and command removals separately reviewed. |
| 6. Ownership/recovery | Local manifests/aggregate, exact future adoption, edit/conflict rules and failure-case matrix reviewed; fault-injection tests remain WFP4/WFP5 implementation evidence. |
| 7. Workspace testing | Fixtures then Angel Primes preview, separate approval/recovery/acceptance per home; no deployment or renders authorized. |
| 8. Phases/observability | Correlated progress, phase timing and per-home errors selected; bounded comparable baseline proposed, not run. |
| 9. Animation | Historical 956-card WFP0 organization/deployment reused; current inventory confirms source/prompt/graph and art-reference coverage. Paired source/prefix fixtures remain later gates; human WFP0 acceptance remains open. |

### Current bounded inventory

| Scope | Observed count |
| --- | ---: |
| Art / animation assemblies | 8,916 / 956 |
| Source-bound prompts | 9,872 |
| Additional retained/reference prompts / manual `_edit` drafts | 13 / 44 |
| Generated Qwen / MiniMax / local FireRed graphs | 8,803 / 956 / 3,141 |
| Existing `poseSource` / animation `source.artCard` paths resolving | 1,104 / 956 |

No current case-insensitive collisions were found in separate source-ID
namespaces, combined source-bound prompt names/flat namespaces, physical
prompt basenames, generated graph basenames or current source-associated
desired home destinations. This is a bounded snapshot, not a future
uniqueness guarantee or completed filesystem validation.

Four generated/special repository basename collision keys involve eight
files; Angel Primes has three ordinary/protected `zz_shots` duplicate-name
keys. Role-aware indexing must retain these copies, not select the first
basename match. The retained legacy Female Prime is additional to the
9,872 source-bound prompts; it is not produced by the current Female Prime
assembly.

| Home | Physical JSONs | Source-bound name matches | Byte-exact candidates | Managed-field-equal candidates | Other holds | Non-case-only placement differences |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Sovereign Territories | 50 | 32 | 8 | 0 | 24 | 32 |
| Drakness | 564 | 506 | 506 | 0 | 0 | 506 |
| Angel Primes | 7,431 | 7,197 | 4,831 | 2,366 | 0 | 908 |
| Sovereign Females | 707 | 684 | 594 | 90 | 0 | 96 |
| Drakn Sisters | 4,568 | 4,438 | 4,433 | 5 | 0 | 673 |

Neither byte equality nor managed-field equality proves ownership. These
are adoption/preview candidates only, not approval. Case-only path changes
need a reviewed Windows casing procedure. The active Sovereign Dawn Series
workflow root is absent; planned homes are not activated. The four main
homes' inspected `.sovereign` areas showed backups, not deployment manifests.

Current `NeutralBase` copies: Angel Primes 80, Drakn Sisters 80, Drakness 8,
Sovereign Females 8. Repo FireRed retains 84 stale `NeutralBase` graphs.
The two ordinary Angelica exceptions and separate protected shot copy remain;
Sovereign Territories has two old-named videos requiring separate review.
These findings do not extend December 4's four-home video retirement.
The configured Female reference workspace lacks all six manual graph
bindings required by eighteen historical recipes; it is not adoption-ready.

### Remove / retain / integrate ledger

| Disposition | Evidence and boundary |
| --- | --- |
| Replace normal placement | `workspace_subdir` single-Hero/stage-first branches and normal deploy/tidy calls: [workflow tool](../../../../tools/workflows/comfy_workflows.py), lines 728-742, 1851, 2486. |
| Verify removal candidate | `stageFolders`: [workspace config](../../../../workflows/workspaces.json), line 227; no scoped executable consumer found, broader confirmation still required. |
| Replace scope representation | Nine home rules become selected subtrees; preserve multiple homes, availability and explicit on-request behavior: workflow tool lines 617-648, 1415-1430. |
| Integrate flat readers | Prompt index, text detection, sibling grouping, input/flow indexes, lint/output sorting and reference bindings; workflow tool lines 1202-1268, 2330-2334; [reference bindings](../../../../tools/generators/reference_prompt_bindings.py), lines 3-18. |
| Replace generated cleanup ownership | [prompt generator](../../../../tools/generators/gen_prompt.py), lines 1080-1105: touched-directory TXT cleanup cannot own omitted siblings in a filtered flat-directory run. |
| Retain real semantics | Stage/template/engine eligibility, inputs, overrides, denoise, video format and staged holds; workflow tool lines 947-1089, 1293-1346, 2337-2417. |
| Integrate special consumers/writers | Candidate/final/shot lifecycles and deploy, cleanup, tidy, pull, setup, input, denoise and final writers; workflow tool lines 1773-3584. Template/backdrop/input/reference writers also need shared safety participation or refusal of managed targets. |

Direct workflow writes and existing backup receipts are not a complete
transaction/ownership system. Cooperative locks do not control external
ComfyUI/manual writers. No coordinated watcher, phase timing or source-to-home
freshness contract was found. Current 131 Qwen graphs differ from source
prompt text, consistent with the handoff's ownBust generation without graph
rebuild; repo/workspace equality is not source freshness.

Proposed minimum fixtures: paired art/video add/move/rename and overlaps;
broken/reused references and duplicate IDs; engine/name/case/role collisions;
partial generated cleanup; exact prefix/sibling/input parity; manual drift;
backup/journal/install/manifest failures and recovery; external writer races;
offline-home partial failure; read-only preview and zero-change rerun.

Baseline plan only: freeze revision, config and representative fixture
inputs; include Drakness dual homes, Angelica division paths, Female
reference/input exceptions and video. Compare equivalent old/new scopes on
the same machine with documented cache/concurrency; measure discovery,
validation, dependencies, prompt/engine generation, comparison, backup/apply
and post-check separately. No benchmark or new runtime tests were run.

**WFP2 remains open:** complete transitive reference closure, filesystem and
reserved/path-length checks, receipt-history ownership adjudication,
unavailable/other-machine inventories and current flow/semantic coverage.
Historical naming/flow archaeology is not required solely to preserve history.
Inventory commands did not intentionally write files; one oversized tool
response was automatically offloaded to host temporary storage.

**December 7 workspace reconciliation evidence:** after the approved deploy
and orphan-cleanup previews, all active workspaces report zero stale, missing
or install-only generated workflows: Sovereign Territories 34 aligned,
Drakness 494, Angel Primes 7,105, Sovereign Females 670 and Drakn Sisters
4,318 (92 and 20 staged workflows remain intentionally held back in Angel
Primes and Drakn Sisters). The cleanup moved 34, 285, 3,398, 505 and 2,392
old-named workflows respectively to backups. A follow-up check exposed a
duplicate-path blind spot: `install_files` keeps only the first same-named
workspace file, so `status` reported the old Drakness
`1_Alpha/1_Prime/Drakness_Qwen_Alpha_1_Prime_Ordered_Audition.json` as aligned
while ignoring the canonical `ordered/` copy. `tidy` did detect the misplaced
copy and refused to overwrite the canonical one. The misplaced copy differed
only in seed/control and UI canvas state; it was backed up with a verified
workspace-local receipt and removed after user approval. The canonical copy
remains byte-identical to the repository. A read-only scan of all active
workspaces found no other misplaced generated duplicates. Angel Primes has
two same-name pairs, each consisting of a generated workflow and a protected
`zz_shots` copy; retain both as separate roles. The WFP2 removal/retain ledger
must make duplicate-path reporting role-aware, not treat protected shots as
generated collisions or cleanup candidates.

### WFP2.L1 launcher and consumer simplification review (December 7)

Read-only review; nothing was removed. Recommendations are preliminary
until the user selects them group by group. Categories: **generate**
(source -> prompts -> repo workflows), **deploy** (repo -> workspace
placement and reconciliation), **capture** (workspace -> repo),
**execute** (inputs, run settings, queueing, outputs, selected renders),
**diagnostic** and **one-time migration**. Execute items move to a separate
future execution-automation plan (below), not to WFP.

Evidence: launcher bodies in `bin\`; `comfy_workflows.py` CLI 3469-3596;
reference counts across `bin\menu.cmd`, `bin\help.cmd`,
`tools\workflows\test_cli_surface.py`, current docs and skills. Any
retirement updates launcher, menu, help, `test_cli_surface.py`, runbooks and
skills together.

**Target generation surface (proposal):** `prompts` and `videoprompts`
(generator only); `make` (workflows); `deploy` (place and reconcile, which
absorbs tidy/cleanup/setup); `refresh HERO|GROUP [--engine E] [--video]
[--dry-run]` as the one end-to-end command, whose dry-run writes nothing;
`pull` (capture); `status` (diagnostic, absorbs list/finals status). The
remaining launchers below are forwarders, migrations or execution work.

**G1 Generate and deploy launchers** — selected December 7: fold the
refresh family into one `refresh`; retire `update`; retire all five deploy
forwarders; fold setup/tidy/cleanup into `deploy` reconciliation and retire
its migration modes; fold `list`/`workspaces` into `status`; keep `fork`.
User requirement for the end-to-end command (owner WFP5): running `refresh`
with **no arguments** uses standard defaults covering every active
workspace and does only what changed since the last successful run (for
example one edited source JSON updates only its affected prompts, workflows
and homes); it stops visibly on conflicts or problems. Subsets (hero, group,
engine, workspace, `--video`, `--dry-run`) are optional flags. Thin preset
launchers may sit on top of `refresh` only where they keep manual use
simpler; no preset may carry its own logic.

| Item | Calls / role | Category | Preliminary |
| --- | --- | --- | --- |
| `refresh HERO [STAGE]` | gen_prompt `--slug` -> make `--apply --create` -> deploy `--apply` -> `sync_inputs` | generate+deploy | **Keep as the one end-to-end command**; add `--engine`, `--video`, group targets; make `--dry-run` write nothing; drop the `sync_inputs` step (execute). |
| `refresh-firered` | Same as refresh with `--engine firered` | generate+deploy | **Retire** into `refresh --engine firered`. |
| `refresh-group GROUP` | gen_prompt `--group`, gen_animation (all cards), make Qwen+MiniMax, deploy | generate+deploy | **Retire** into `refresh GROUP`; regenerating every video prompt for one group is a defect. |
| `animate HERO` | gen_animation (all cards; ignores HERO) -> make/deploy MiniMax | generate+deploy | **Retire** into `refresh HERO --video`; same defect. |
| `prompts`, `videoprompts` | gen_prompt / gen_animation | generate | **Keep** (low level). gen_prompt's positional single-card back-compat and folder-or-stage `--stage` are legacy forms to drop in WFP4. |
| `make` / `update` | make `--apply --create` / make `--apply` | generate | **Keep `make`; retire `update`** (near duplicate). |
| `deploy`, `deploy-group`, `deploy-curated`, `deploy-shots`, `deploy-templates`, `publish` | `deploy` with `--hero`/`--group`/`--include curated`/`--include shots`/`--templates`/`-w` | deploy | **Keep `deploy`; retire the five forwarders** (`publish` and `deploy-group` are pinned by `test_cli_surface.py`). |
| `setup-workspace` / `setup` | deploy + tidy + cleanup + status | deploy | **Retire** once `deploy --apply` places by source, backs up stale generated files and reports status. |
| `tidy` | Move loose workspace files into generated/curated/test folders | deploy | **Fold into deploy reconciliation**; WFP5 previously proposed folding finals sort/reclassify into it (see G3). |
| `cleanup` | Back up redundant/non-home/orphan copies | deploy | **Fold `--orphans` and stale-copy backup into deploy; retire** `--prefix-map`, `--retire-planned-home`, `--loose` and deploy `--mode patch` (migration modes). |
| `fork` | Copy a generated workflow to `workflows/_curated` (42 files) for hand edits | capture | **Keep** as the manual escape hatch, unless the user retires curated workflows. |
| `status`, `workspaces` (=`list`), `workspace-backup-check` | Repo/workspace comparison; inventory; backup receipt check | diagnostic | **Final: keep `status`; fold inventory and backup verification into it; retire the other launchers.** Role-aware duplicate reporting is implemented in WFP5/Slice 6. |

**G2 Capture and protected stores** — selected December 7: keep `_shots`,
`_curated` and `_test` (and their `zz_` workspace folders) as protected
roles; retire `pull-shots`, `pull-templates` and `--include-legacy`. The
user still edits `zz_` items, so plain `pull` must stay the simple way to
capture them back into the repo; anything else unused is retired and can
return later if needed.

| Item | Role | Preliminary |
| --- | --- | --- |
| `pull`, `pull-shots`, `pull-templates` | Capture workspace edits; `--only` shots, templates or finals; `--include-legacy` | **Keep `pull`; retire both forwarders** (`pull-templates` has no doc references); drop `--include-legacy` and `--only finals` with G3. |
| `workflows/_shots` (52), `_curated` (42), `_test` (7); `zz_Shots`/`zz_Curated`/`zz_Test` | Protected hand-made workflows | **Keep** as explicit protected roles; never cleanup candidates; role-aware duplicate reporting. |
| Staged holds | Held-back staged scenes | **Keep** (real semantics). |

**G3 Finals lifecycle (carries WFP3.C1)** — repo `workflows/_candidates` and
`workflows/_final` do not currently exist; the 72 candidates were retired.
**Selected December 7: retire the whole `finals` command** (all eight
actions), `finals.py`, `test_finals.py`, the candidate/final constants and
the `finals` choices in `deploy --include` and `pull --only`. The future
execution plan designs render selection from a clean start. This resolves
WFP3.C1. The user's broader direction: `comfy_workflows.py` (about 3,600
lines) signals accumulated complexity; retiring unused code is the first
step to a daily-use baseline. The table below is the pre-decision record.

| Action | Role | Preliminary |
| --- | --- | --- |
| `finals status` | Report candidates/finals/strays | **Fold into `status`** or retire with the rest. |
| `finals sort`, `finals reclassify` | Re-file saves by parsed filename (workspace / repo) | **Retire**; filename classification is the legacy model source placement replaced. |
| `finals promote`, `pull`, `deploy`, `images`, `record` | Choose a render, capture it, place it, copy final art, record seed/denoise/input | **Move to the execution plan and freeze**; selected renders are execution results, not generated sources. |
| `tools/workflows/finals.py` | Name parsing for the above | Follows its callers; drop `X_Pose` aliases in `test_finals.py`. |

**G4 Inputs, run settings and migrations** — selected December 7 and
narrowed at implementation (see R1d-inputs: the photo library keeps
`inputs set`/`reset`/`photos` and `sync_inputs`): **retire**
the `inputs` and `denoise` commands/launchers and `sync-inputs`/
`sync_inputs.py` now (the execution plan starts clean), and retire
`backdrop`, `migrate_hairstyle_component.py` and `patch_hero_negatives.py`.
Implementation guards: generation and deploy must keep preserving existing
in-workflow input picks; `tools/art/library_sync.py:70` calls
`sync_inputs` and needs a library-plan disposition before that module goes.
Slice 4d removes the per-hero generated-image map and `inputRoles`, retaining
the photo library's `photos` map and the explicit brand collage assignment;
retiring the remaining input commands is a separate G4 implementation step.
User direction: re-check
each step against the simplification goals, balance preset launchers
against remembering arguments, scale back first and add back only when
needed.

| Item | Role | Preliminary |
| --- | --- | --- |
| `inputs` (status/pull/reset/fix/set/photos) | Choose/repair workflow input images | **Move to execution plan.** Generation must still preserve existing input picks on regeneration (WFP4). |
| `denoise` | Plan/reset denoise values in deployed workflows | **Move to execution plan**; template defaults stay in templates. |
| `sync-inputs` (`sync_inputs.py`) | Copy referenced input images into workspace input folders; also called by `refresh`, `refresh-firered` and `tools/art/library_sync.py` | **Move to execution plan**; remove from `refresh`. |
| `backdrop` (`backdrop.py`) | One-time cream -> light-grey wording migration | **Retire**; remaining "cream" text is intentional (optional cream backgrounds and negatives). |
| `align_templates.py`, `video_templates.py` | Template resize alignment; MiniMax template link check | **Keep** (generation templates; the MiniMax builder was retired December 8). |

**G5 Scaffolders and one-time generator migrations** — selected December 7:
keep the six scaffolders (prefix-aware in WFP4), remove the gen_prompt
legacy pose fallbacks after verification, retire the two migration scripts.

| Item | Preliminary |
| --- | --- |
| `scaffold-alpha-poses`, `scaffold-angels`, `scaffold-characters`, `scaffold-edit`, `scaffold-generic`, `scaffold-sister` and shared helpers (`scaffold_hero_core`, `scaffold_angel_library`, `scaffold_studio_library`, `template_paths`) | **Keep** (launcher-backed authoring); make card placement prefix-aware in WFP4 (`scaffold_alpha_poses.py:88`, `scaffold_edit.py:170`, `scaffold_sister_studio.py:65`). |
| `migrate_hairstyle_component.py`, `patch_hero_negatives.py` | **Retire**: no launcher, import or test; no inline `hairStyle` remains in art data (only the schema property). |
| gen_prompt `pose-female-human` / `standing-a-pose-legacy-*` fallbacks (`gen_prompt.py:354,846-849`) | **Verify then remove** in WFP4. |

**G6 Art audit launchers** (art-data tooling, not WFP generation) — selected
December 7: retire the four forwarders; keep `audit NAME`.

`audit NAME` already dispatches identity, negation, library, style and codex.
**Preliminary: keep `audit`; retire the `identity-audit`, `negation-audit`,
`style-audit` and `codex-drift` forwarders** (`style-audit` is in the menu).
`art-refs`, `extract-literals` and `duplicates` are outside this review.

**G7 Execution modules -> future execution-automation plan** — selected
December 7: **retire** the reference pilot (modules, `render-reference`,
`render-gallery`, their tests and menu/help/skill references); the future
execution plan starts clean. In the same removal, decide whether the
`RETAINED`/`SHARED` prompt files under `reference_prompt_bindings.PROMPT_ROOT`
are still used by anything else; if only the pilot needed them, drop the
bindings module and its generation imports rather than keeping a mapping.
Done in R1e (see WFP2 progress). The paragraph below is the pre-decision record.

`render-reference`/`reference_rendering.py`, `reference_execution.py`,
`render-gallery`/`reference_gallery.py`, `reference_outputs.py`,
`reference_comparison.py`, plus G3 execution actions and G4 inputs/denoise/
sync-inputs. **Preliminary: freeze unchanged (WFP3.R1) and transfer
ownership to the new plan.** Coupling to resolve there:
`reference_prompt_bindings.py` (hard-coded `RETAINED_SOURCES`,
`RETAINED_PROMPTS`, `SHARED_PROMPTS`) is also imported by generation
(`gen_prompt.py:33,1094`, `source_naming.py:112`, `comfy_workflows.py:1107`,
`scaffold_edit.py:269`, `scaffold_sister_studio.py:61`) as reserved names.
Keep the reserved-name check until the execution plan replaces the mapping.

**G8 `workspaces.json` keys** — selected December 7: remove `stageFolders`
and the dead `layouts`/stage-first branch; verify the one- and two-reader
keys in WFP3 and retire those already covered; output roots go with the
execution plan. Done in R1f (`stageFolders` and `layouts` branch removed).

| Key | Readers | Preliminary |
| --- | --- | --- |
| `stageFolders` | 0 | **Remove.** |
| `layouts` (read by `workspace_subdir` for "stage-first") | key absent | **Remove the dead stage-first branch.** |
| `homes` | 9 | Replace with selected subtrees (existing ledger). |
| `exclude`, `homes.excludeHeroes` | 1-3 each | **Retired** in C1 (Dec 8): no `X_` files in repo/installed workspaces and no Female/Male Angel Primes sources. |
| `stageEngines` | 0 | **Retired in slice 4c:** engine eligibility is defined by each engine's derived-stage `phases` list. |
| `textGroups` | 1 | Move text-to-image classification into sources in WFP3. |
| `skipGroups` | 1 | **Retired** in C2 (Dec 8); all source groups generate, while deploy skips planned/uninstalled workspaces. |
| `stageTemplates` | 1 | Keep until the phase/template contract is implemented. |
| `sharedOutput`, per-workspace `output` | 16 / workspace | **Move to execution plan** (output roots). |
| `photos`, `likeness`, `storageRoots` | many | Library plan; out of WFP scope. |
| `engines`, `templates`, `standardSize`, `denoise`, `paths`, `installsRoot`, `workflowsSubpath`, `workspaces`, `sharedInput` | many | **Keep** (real semantics or roots). |
| `inputs` | 1 | Keep only the explicit Sovereign Territories collage assignment; retire generated per-hero image maps in slice 4d. |
| `inputRoles` | 0 after slice 4d | **Retire**; first-shot photo inputs and downstream placeholders are derived from source folders and names. |
| `referenceWorkspace` | 2 | **Retired** in C1 (Dec 8); preserve the `Reference/` path exclusion globally rather than tying it to a workspace name. |

The December 8 C decision supersedes the earlier preliminary dispositions
above; `textGroups` remains explicitly owned by WFP3.

**ComfyUI workflow execution plan.** The user asked for a separate future
plan covering automatic execution of ComfyUI workflows, distinct from
generation and deployment. December 7: the analysis-only, holding
[execution plan](../superseded-prompts/2026-12-07-comfyui-execution.md) records lessons from the
retired finals, input/denoise and reference-pilot code and owns WFP8 as EX1.

### December 8 step-back review

After R2 step 1 and the letter-case fix the user asked for a re-assessment
of everything from generation through storage, deploy and pull, keeping
the goal: names drive behavior, and mappings or special kinds that only
existed to make things work are removed. Execution stays in the
[execution plan](../superseded-prompts/2026-12-07-comfyui-execution.md). Topics are decided in
sequence; implementation follows as WFP2.L3 in small, previewed commits.

**A+B. Two workflow classes and a simpler pull (decided).** Today the code
handles eight kinds (generated, templates, curated, test, shots, staged,
hand-made, install-only), each with its own folders, renames or prefixes.
Selected:

- Two classes. *Generated* workflows come from sources, are disposable,
  are patched by deploy and are never pulled; a hand-edited one is
  reported by `status` (move it under `zz_` to keep it). *Custom*
  workflows are anything in a workspace `zz_*` folder: `pull` mirrors them
  to `workflows/_custom/<Workspace>/<same relative path>` and deploy puts
  them back. Files saved at a workspace root are personal scratch: left
  alone, not stored. Templates (`ST*`) remain the one special case.
- `pull` rewrites only the folder of each Save node in a custom workflow
  to `_custom/<Workspace>/<zz_ path>/`, keeping each node's file-name part,
  and writes the same change to both copies after a backup. No hero/set
  parsing; old renders are not moved. (User selected the workspace rule
  but asked for more background; revisit before implementation if wanted.)
- Deleting a `zz_` file in a workspace removes its repo copy on the next
  pull (mirror; git keeps history).
- Retire `fork`, `pull --force` for generated files, the Drakness
  `"pull": false` flag, the `zz_Curated_`/`test_` name prefixes and
  `curated_name` (existing names untouched), curated/test/shot prefix
  helpers, shot conflict handling (impossible with per-workspace folders)
  and the separate curated/test/shots stores.
- Migration must not lose anything: mirror every workspace's `zz_*`
  folders into `_custom` (Drakness curated files exist in both Drakn
  Sisters and Drakness and are stored once per workspace), prove every
  one of the 102 existing `_curated` (43), `_test` (7) and `_shots` (52)
  files has a matching copy or place it explicitly, then remove the old
  folders. This also captures Angel Primes' `zz_Candidates` (73),
  `zz_Snaps` (16) and lowercase `zz_shots` (38), which are not stored
  today. Preview first; workspace writes need approval.

**F. Generated workflows leave git (deferred December 8).** Slice 2 did
this (`6717fd692`) and was reverted the same day: untracking makes the
other machine's pull delete its generated workflows until someone runs
`make` by hand. The user keeps them in git until a process exists that
needs no manual step on another machine. The original decision text
follows for that later revisit. Stop tracking generated
workflows now (`workflows/<set>/`, about 9,900 files); keep generated
prompts tracked until WFP7 so wording changes stay reviewable, then ignore
them too. `_templates`, `_custom`, `prompts/_edit` and `prompts/_reference`
stay tracked. Mechanics: add the ignore rules and `git rm -r --cached` the
set folders (files stay on disk, history keeps old versions, no history
rewrite). The other machine's pull then deletes its local copies; it must
run `make` before deploying, so the commit and runbook say so. `status`
and deploy previews replace diff review; the December 8 repo letter-case
test is retired with the tracking (the `write_wf`/deploy case handling
stays).

**C. Config mappings become naming rules (selected, updated at implementation).**
Per-hero generated-image entries and the source-folder role map are removed;
the only explicit image assignment retained in `inputs` is the
Sovereign Territories collage.

- Original photos remain in the photo library's `photos` map.
- The default for folder-defined first shots remains the original photo:
  `1_Alpha/1_Prime` and `1_Alpha/2_Bare/base|neutral`.
- Every other image workflow uses one per-hero placeholder: the
  `Alpha_2_Bare` placeholder if a source for that phase exists, otherwise
  `Alpha_1_Prime`. `_00001_` marks the placeholder; it does not assert that a
  real image exists or infer image lineage.
- Remove the 191 generated-image entries and the exceptional
  `Female_Qwen_Alpha_1_Prime_00020_.png` value; no workflow or source file is
  renamed by this config change.
- Retire all 12 `inputRoles` entries rather than merging their old role names
  into a new mapping. Actual downstream image choices remain manual and
  belong to the separate runner/GUI design.
- `stageEngines`: merge into `engines.*.phases`, using derived workflow-stage
  IDs rather than source-folder names; implemented in slice 4c.
- Retire `homes.excludeHeroes` (Angel Primes has no Female/Male sources),
  `exclude: X_*.json` (no `X_` files remain) and `skipGroups` (generate
  everything; deploy only where a workspace is installed). `homes.excludeHeroes`
  and `exclude` are retired in C1; `skipGroups` is retired in C2.
- `referenceWorkspace`: retired in C1 after the workspace-name dependency was
  removed; the top-level `Reference/` path remains excluded in every workspace.
- `textGroups`: move text-to-image into the sources in WFP3.
- Keep `templates` (including the existing workflow-stage keys), `denoise`, `standardSize`,
  `stageTemplates` and roots; `photos`, `likeness`, `storageRoots` and
  workspace `output` stay with the library and execution plans.

**D. Input defaults and picks (selected).** First-shot behavior stays
folder-defined and photo-first; ordinary Alpha 2 Bare workflows remain
downstream, not photo-first. Other image workflows receive the common
placeholder rule above. Keep the explicit collage input. `inputs set` accepts
only `--photo [--flow]`; `--prime/--bare/--apose` and other per-stage
selection flags are retired. `inputs reset` restores the rule-based defaults
and still stops before overwriting an unrecorded workspace choice unless
forced; the `photos` action remains with the photo library until its G4
disposition. `make` and deploy preserve existing LoadImage choices.
Per-batch/downstream image selection belongs to the runner/GUI design in the
execution plan.

**E. Command end state (decided).** Daily use is `refresh`, `status` and
`pull`. `refresh [HERO|GROUP] [--engine qwen|firered|minimax|all]
[--stage S] [--workspace WS] [--dry-run]` replaces `refresh`,
`refresh-group`, `refresh-firered` and `animate` (G1, R3; no-argument run
covers active homes, stops on conflicts, `--dry-run` writes nothing). New selections:
`videoprompts` merges into one `prompts` launcher running both generators,
and `workspace-backup-check`/`backup-check` folds into
`status --workspace WS --backup RUN`. Already decided: `list`/`workspaces` into `status`
(R2), `fork` retired (A+B), `--class` becomes `--stage`, `inputs` reduced
(D), `make`/`deploy` kept as low-level steps, scaffolders kept (G5).

**G. Housekeeping (decided, all accepted).**

- FireRed is generated into the normal set folders like Qwen and MiniMax
  (names already differ by `_FireRed_`); drop `engines.*.dir` and the
  `workflows/.test` test-kind handling so deploy/status treat every engine
  alike (this also settles the Sovereign Females FireRed `_AR` root file).
- Delete the ignored `workflows/.sync` (2.6 GB of September-October deploy
  backups no code reads) and the stale module docstring that mentions it.
- Move `workflows/_archive/handcrafted` (39 hand-made) into
  `workflows/_custom/_archive/`; remove the rest of `workflows/_archive`
  (`legacy-layout` 74, `frame-retirement-20261019` 55, `legacy-x-pose` 2,
  old templates) and `prompts/_archive` (71); git history keeps them.
- Deploy renames workspace folders to their source letter case (Angel
  Primes hero folders are still capitalized), previewed first.
- Replace "staged held back" with "N staged scenes not deployed (add with
  `--include staged`)" and list them per scene in `status`.

Slice 1 progress (December 8): the deploy wording is changed (the
per-scene `status` list comes with the R2 `list` -> `status` step); the
module docstring no longer cites `.sync`, `deploy --curated` or
`inputs --fix`; `handcrafted` is moved to `workflows/_custom/_archive/`
with history (the end-of-file hook exclusion covers it). The removal
inventory found two readers the decision did not cover:
`tools/workflows/video_templates.py` builds the MiniMax templates from
`workflows/_archive/ST6_MiniMax_Video_legacy.json`, and about 30
hand-curated `data/art` notes cite `prompts/_archive/...` files as their
source. User decisions (December 8): the builder is retired
(`video_templates.py` now only checks the live templates' links) and the
legacy file removed; the rest of `workflows/_archive` (133 files) and
`prompts/_archive` (72) stay, because a content check found no other copy
of any of them in the repo or the workspaces. `.sync` held 19 hand-made
Enchanted Evening workflows (`20261003-235112-retired-handmade`) found
nowhere else, including git history; they are rescued byte-identical to
`workflows/_custom/_archive/retired-handmade/` before `.sync` is deleted.

Slice 3 (December 8): FireRed workflows are generated next to the Qwen and
MiniMax ones in `workflows/<set>/<Hero>/` and tracked in git (user choice;
2,924 files moved from the ignored `workflows/.test/firered` with contents
unchanged, one `_AR` -> `_Ar` case fix). `engines.firered.dir`,
`engines.minimax.dir` and `engine_roots` are retired. The stale
`Female_FireRed_Alpha_1_Prime_Audition.json` (no source) was set aside in
`tmp/retired-firered/`. The deploy previews show only the expected
Sovereign Females root move and stale removal; the 25 Angel Primes skips
are the user's newer lowercase `zz_shots` work, owned by slice 5 (A+B).

Slice 4a (December 8): removed the unused `homes.excludeHeroes` rule (no
Female/Male Angel Primes sources), the `X_*.json` exclusion (no matching
files in the repository or installed workspaces), and the
`referenceWorkspace` mapping. `Reference/` remains excluded by path in all
workspaces so reference jobs are not indexed or patched. Updated the schema,
workflow index/reconcile paths, guard test and runbook. The 192 role-based
input filenames were verified: 191 follow the source-derived naming rule;
Female Prime is the one exception. Slice 4d removes those per-hero generated
image mappings and `inputRoles`; text-to-image classification remains for
WFP3.

Slice 4b (December 8): retired `skipGroups`; the 80 existing Drakn Bound
and Elder Dragon prompts now build the 130 eligible workflows (80 Qwen,
50 FireRed) in the tracked set folders. Both planned groups remain skipped
by deployment because their workspaces are not active/installed. Targeted
`make --create --dry-run` previews were clean before creation. The unfiltered
preview also reports one unrelated update to
`sovereign-females/Female/Female_FireRed_Alpha_1_Prime.json`; it was not
written or included in this increment.

Slice 4c (December 8): removed `stageEngines` and the separate FireRed
source-folder filter. `engines.qwen.phases` and `engines.firered.phases` now
use derived workflow-stage IDs, preserving the existing `polish`-Qwen /
`final`-FireRed boundary even though both stages come from `6_Finish`.
The pre-change and new eligibility sets matched exactly: 8,882 Qwen and
2,974 FireRed items, with no additions or removals. The unfiltered make
preview reported 0 created, 1 unrelated Female FireRed update, 11,855
unchanged and 0 missing; it was not written. All 108 workflow tests and
`bin\check.cmd` passed.

Slice 4d (input defaults): removed `inputRoles` and generated per-hero image
maps, retaining the explicit Sovereign Territories collage. First-shot
workflows still default to the hero photo; all other image workflows use the
Alpha 2 Bare placeholder when that source phase exists, otherwise Alpha 1
Prime. `inputs set` now accepts only `--photo [--flow]`; reset keeps its
manual-choice guard and skips copying synthetic placeholder names. The
photo-library sync helper also recognizes the new placeholder pattern.
No generated workflows, ComfyUI workspaces or images were written, deployed
or rendered.

### Slice 4d closeout

**December 8 decision:** Preserve the original photo for Prime and dedicated Bare
base/neutral first shots; ordinary Alpha 2 Bare remains a downstream workflow.
All other image workflows use one per-hero placeholder: Alpha 2 Bare when a
source exists in that phase, otherwise Alpha 1 Prime. The Sovereign
Territories collage remains an explicit exception. This removes stage-by-stage
image configuration without pretending a placeholder is a chosen render.

**Scope:** The `inputs set` interface now configures only the source photo
(`--photo [--flow]`); existing-workflow image choices remain guarded by
`inputs reset`. This slice did not retire or extend the remaining input
management lifecycle; it remains under the approved G4 disposition. No
execution runner, schema, workspace or rendering changes were included.

**Validation:** With `TEMP`, `TMP` and `TMPDIR` set to ignored repository
`tmp`, the focused test command passed (128 tests, 115.535 seconds):

```powershell
$env:TEMP='C:\Soverign-Territories\soverign-territories\tmp'; $env:TMP=$env:TEMP; $env:TMPDIR=$env:TEMP; & 'C:\Python314\python.exe' -m unittest tools.workflows.test_comfy_workflows tools.workflows.test_cli_surface
```

`cmd /c bin\validate.cmd --scope workflow --dry-run` selected ten modules.
An earlier workflow-scope check stopped in
`tools.generators.test_gen_prompt_extends` because three in-progress Female
footwear source cases lacked `EDIT_NAME`/`LEGS_FEET` values and the
scaffold-count expectation had changed from three to four. Those source edits
were preserved; the broader check is not reported as passing.

No prompt/workflow regeneration, workspace deployment, image copy or render
was performed in this slice.

### December 8 footwear template fix

The user switched all 176 `3_Footwear` sources to
`footwear-preserve-reference-human.txt` (the previous pose template forced an
outfit change and lost the footwear) and asked that the JSON stay unchanged.
The template now leads with the footwear edit and `Footwear:` line, restates
the character's hair, bust, eyes, skin and legs, and drops `EDIT_NAME`; the
generator fills `{{FOOTWEAR}}` from either `footwear` or `legs_feet`. The pose
scaffolder adds no `-a` variant for footwear sources (their input is already
A-pose) and accepts source subfolders below the phase folder, matching the
validator; six Drakness Prime variants had stale `poseSource` paths from the
December 7 folder move and were repointed. Repo-only regeneration changed
186 prompts and 186 workflows and nothing else. The 184 generator tests,
`scaffold_alpha_poses.py --check` (1,102 planned, 0 missing) and
`bin\check.cmd` passed. Not yet deployed.

### December 8 source-name reset

The user selected removal of the experimental `-audition` marker from every
source name, not just the earlier 137 `0_Edit` subset. The repository-only
reset renamed 217 art source JSON files (211 trailing markers, six internal),
rewrote 111 exact JSON path references, and removed the remaining current
`name`/`edit_name` labels containing the marker (including 70 additional
cards); historical `notes` were preserved. The suffix fallback/stripping was
removed from `scaffold_edit.py`, `scaffold_alpha_poses.py` and `art_layout.py`.
The post-reset source scan found 8,916 art sources with unique prompt names
and no normalized prompt/workflow destination collisions. The source-owned
Bare Figure A-pose correction and footwear template fix were included in the
repository regeneration.

**Regeneration and deployment closeout (December 8):** the 187-test
`tools.generators.test_gen_prompt_extends` suite passed; `scaffold-edit
--check --summary` reported 0 missing and Alpha poses reported 1,102 planned,
0 missing. Art prompt generation produced 8,916 prompts; animation prompt
generation produced 956 unchanged prompts. Qwen/FireRed generation created
260 workflows, updated 253 and left 11,343 unchanged; MiniMax left all 956
unchanged. After verifying unique replacements, the exact 217 obsolete
audition-named art prompts and 260 workflow masters were removed. All five
installed active workspaces now report zero stale, missing or install-only
generated workflows. Drakness changed 6/added 6/updated 18; Angel Primes
changed 132/added 132/updated 220; Sovereign Females changed 68/added
68/updated 35; Drakn Sisters changed 60/added 60/updated 180. Workspace-local
backups were verified. Angel Primes' 25 changed `zz_Shots` and the staged
workflows in Angel Primes and Drakn Sisters were left untouched. Existing
workspace-local input choices were preserved; status still reports 35
mixed hero/role choices across Drakness, Angel Primes, Sovereign Females and
Drakn Sisters, separate from generated-workflow alignment. Sovereign Dawn
Series is configured active but was absent from disk, so it was not deployed.
No images were rendered.

The first prompt-cleanup preview exposed a producer-boundary bug: it listed
1,173 candidates, including 956 valid animation prompts alongside the 217
obsolete art prompts. Only the exact obsolete art prompts were removed.
`cleanup_orphans` now excludes generated `Hero_Video_*` prompts, with a
regression test covering preview and apply. WFP2 still owns the wider
read-only cleanup/consumer inventory; this closes only the observed false
positive and does not authorize WFP3. Final checks passed:
`cmd /c bin\validate.cmd --scope workflow --check` (all ten selected modules)
and `cmd /c bin\check.cmd` (hooks, Markdown, PowerShell analysis and
data/schema validation).

### Clean-slate standard clarification (December 6)

The user accepts additional repository source JSON renames, replacement and
cleanup of owned generated artifacts, and loss of item rename continuity to
establish a streamlined new standard. Existing names/output metadata are
not constraints requiring permanent aliases or compatibility. The
[design clarification](../../../design/art-workflow-generation.md#clean-slate-baseline-clarification-december-6)
is canonical; the [sample](../../../design/art-workflow-generation-examples.md)
now includes candidate source normalizations and distinguishes source
removal from a workspace selection change.

WFP2 verifies current consumers and genuine exceptions, not historical
continuity for its own sake. WFP3 must settle the complete source/name/variant,
semantic and reference contract; WFP6 owns the exact cutover/reset/removal
preview. This is authority in principle for the direction, not an executed
reset, move, schema edit or workspace publication.

The preceding read-only design review exposed concrete gaps. The
[naming and identity standard](../../../design/art-workflow-generation.md#naming-and-identity-standard-december-6)
now resolves each, with
[exact fixtures](../../../design/art-workflow-generation-examples.md#exact-standard-fixtures):

| Gap | Standard resolution |
| --- | --- |
| 210 stems not starting with their folder slug | Rename once: 50 Drakn Bound (`zephyr-` -> `zephyr-galeheart-`), 160 Sovereign Dawn cards (`worker-carpenter-card` -> `workers-card-carpenter`); plus `female-alpha-prime` -> `-audition` (reference prompt collision). Done December 6 as 235 renames; see step 2a. |
| Names dropping phase numbers break predicates | Keep the numbered sub-phase in names (`Angelica_Alpha_1_Prime`); 3,570 art names unchanged, zero collisions across 8,916 art and 956 animation sources. |
| Name-predicate semantics | First-shot/photo defaults and FireRed face lock come from source folders; downstream defaults use one source-derived placeholder rule; 42 `inputRoleOverrides` are removed without adding a source `input` field. |
| Engine availability | Configured per phase (FireRed: `1_Alpha`, `5_Scenes`, `6_Finish` final, `brand`, `card`); no file-existence eligibility, no per-name map. |
| `output` fields and path references | Remove `output`; `poseSource`/`source.artCard` name a stem and are rewritten with any rename. |
| Prefix/subsection examples | Literal source path plus retained subsection algorithm; video subsections use the same format. |

User selections, December 6 (follow-up):

- Accepted: 35 sources become first shots by folder (32 `ordered\*-audition`,
  3 Drakness `PonytailTest`).
- Accepted: every workflow gets a convention-following output directory,
  whether or not the subsection algorithm drove it; a base workflow may
  render in the family folder while its siblings use subdirectories.
- Accepted: drop the 132 partial FireRed test workflows (`2_Studies`,
  `3_Layers`, `4_Wardrobe`); those phases may be configured later.
- Approved: remove the `output` field from sources and `art-card.schema.json`
  in WFP3 (schema before validator/code).
- Selected: input pre-fill stays folder-only; delete the 21-source
  `inputRoleOverrides` and celestial exception; no source `input` field.
- Selected: rename the 10 `-prime-input-` footwear sources to `-prime-`.

No runtime probe or inventory was repeated for this documentation update.
Meaningful engine/input behavior, authored content and protected workspace
files remain separate from expendable naming history. Existing safeguards
are not removed by this clarification.

### WFP3 contract slice (approved December 6)

The user approved this slice and merged the cutover into iterative work:
nothing is in production, so "cutover" means changing sources, generators
and generated outputs together until the new standard works, not a separate
migration event with legacy compatibility.

1. **Schema:** remove `output` from `art-card.schema.json` and every source.
   Identity is the filename stem, case-insensitively unique per kind.
2. **Links without image guesses:** `poseSource` (records which assembly
   the pose was scaffolded from) and `source.artCard` (borrows an art card's description for a
   video's first frame) are text links between sources; they name the target
   stem and the validator rejects dangling links. Remove animation
   `source.image` (956 guessed `..._00001_.png` filenames shown only as a
   prompt note); the prompt keeps "(choose the image to animate)". No source
   field pre-selects a specific image.
3. **Concise `workspaces.json`:** per-phase engine availability; delete
   `inputRoleOverrides` and other legacy entries the new rules make unused.
   Keep genuinely used configuration; remove `inputRoles`, generated
   per-hero image maps and other legacy entries made unused by the new rules.
   The December 8 C decision superseded the `stageEngines` retention; see the
   merged phase allowlists above.
4. **One naming function:** a single module turns a source path into prompt
   name, workflow name(s), installed path and render prefix; all consumers
   listed in the design use it. Tests use the exact fixtures.
   *Step 1 implemented December 6:* `tools/generators/source_naming.py`
   (parse, names, paths, `render_prefixes`) now owns the subsection
   algorithm, `ENGINES` and `flow_suffix`; `comfy_workflows` imports them
   unchanged. `test_source_naming` (6 fixture tests) and
   `test_comfy_workflows` (124) pass. A read-only scan parsed every source
   except the 210 scheduled renames, with zero prompt-name collisions.
   Consumers are not yet switched (step 2).
   *Step 2a (source renames) done December 6:* 235 `git mv` renames (50
   Drakn Bound, 174 Sovereign Dawn cards including 14 equipment cards, the
   female prime audition and 10 footwear `-prime-input-` stems) with
   `artId`, `poseSource`, `source.artCard` and note paths rewritten. Every
   art and animation source now parses. `output` fields are unchanged until
   generators switch; `art_layout`'s footwear suffix list and the
   validator's scene-prefix check now use the full hero-folder slug.
   `bin\check.cmd` and the affected generator, validator, workflow and
   likeness suites pass. Open: the first-shot scaffolder still emits
   `<slug>-alpha-prime.json`, which would recreate the female collision.
   *Step 2b (library scan) done December 6; temporary naming workaround
   retired December 8:* the original scan treated five Female `0_Edit`
   names as reserved by the then-active shared-reference binding, and those
   files received an `-audition` suffix. The reference binding and pilot were
   retired December 7. The December 8 reset removed the marker from the
   complete 217-source batch; it is not a permanent source-name distinction
   or scaffold slot-filling rule.
   *Step 2c (generators and index) done December 6:* `gen_prompt` and
   `gen_animation` write flat source-named prompts
   (`prompts/<group>/[<division>/]<Hero>/<Hero>_<Words>.txt`) and ignore
   `output`; `comfy_workflows.prompt_index` iterates sources through
   `source_naming.scan`. First shots are folder-decided (`1_Alpha/1_Prime`,
   `1_Alpha/2_Bare/base|neutral`), the FireRed face lock is `1_Prime` only,
   at this point FireRed workflows were built only for `engines.firered.phases`
   (`1_Alpha`, `5_Scenes`, `6_Finish`, `brand`, `card`), and input roles come
   only from folder-keyed `inputRoles`. `inputRoleOverrides`,
   `minimax.classes`, `firered.classes` and the celestial special case are
   removed. Subsection directory stripping now compares word tokens (fixes
   `custom-silhouette` + `..._Custom_Silhouette_One`). Render prefixes and
   therefore workspace/final destinations use the lowercase source folder
   (`female/0_Edit/...`). Regenerated 8,916 art and 956 video prompts
   (9,872 nested prompts removed) and repo workflows: Qwen 8,803, MiniMax
   956, ignored FireRed test root 2,925; 5,139 stale tracked and 1,436
   ignored FireRed workflows removed; `make` is idempotent afterwards.
   `workflows/_curated` is untouched. Hand-tuned state keyed by old names is
   lost by agreement. Comfy (114), prompt (187), naming (9), reference
   execution (51) and validation isolation (6) suites and `bin\check.cmd`
   pass. Open: `outputNamespaces`, scaffolders still writing `output`,
   remaining consumers, schema/validator (`output`, `source.image`).
   *Steps 2-3 (output settings, schema and validator) done December 7:*
   `outputNamespaces` is removed from `workspaces.json`, its schema and
   `comfy_workflows`; the first render-prefix folder is always the source
   group. The art-card schema no longer requires or defines `output`, and
   `validate_data` no longer reads it: scene, staged and card-placement
   checks use the source path, and the new `check_source_names` runs
   `source_naming.scan` so prompt-name collisions fail validation. The
   output-only mutation cases are replaced by "two sources naming the same
   prompt" (isolated quick run 19/19; the full run's only failure before the
   fix was this case). Data still carries `output` (8,916 art) and
   `source.image` (956 animation) until step 4, after the consumer and
   scaffolder review; `isolatedOutputGroups` remains only for
   `organize_outputs`, pending that review.
   *Consumer review and step 4 done December 7 (selections in the
   [design](../../../design/art-workflow-generation.md)):* `output` was stripped
   from 8,916 art sources and `source.image` from 956 animation sources by
   line removal with a parsed-equality check; the validator rejects both
   (two new mutation cases). Video prompts now always ask for the image to
   be chosen (956 one-line changes; MiniMax workflows unchanged). Retired
   `prime_compare`, `organize_outputs` with `isolatedOutputGroups`,
   `rename_inputs`, five one-time scaffolders, the 72 pre-cutover candidates
   and the finals rename aliases. Kept scaffolders and `art_layout` derive
   names and collisions from the source path.
   - [x] WFP3.R1 Revisit the frozen manual-Qwen `reference_execution` pilot
     with the naming and process review (owner: this plan; user decision
     December 7: "a TODO for another day"; not active work). Decided
     December 7 (WFP2.L1 G7): retire the pilot; removal is implementation
     work and the future execution plan starts clean.
   *X_Pose retirement done December 7 (user selections below):* the 20
   drakn-bound and elder-dragon `<hero>-x-pose` cards moved to
   `1_Alpha/1_Prime/<hero>-alpha-prime` with stage `alpha`; their prompts are
   now `<Hero>_Alpha_1_Prime` (dragons byte-identical; bound men gain the
   angel-men Prime lines for lighting, camera, likeness and crop negatives).
   Removed the X_Pose input inference, the `X_Pose_00001_` placeholder (now
   `Alpha_1_Prime_00001_`, no generated workflow changed), the legacy
   workflow branch and the `X_Pose`/`Alpha_2_Bare_Skin` default slots;
   `identity_audit` now finds bound heroes' Primes (42/42 pass). Hand-made
   `_curated`/`_shots`/`_test` X_Pose workflows and the likeness
   render-prefix reader are unchanged.
   - [x] WFP3.D1 Deploy preview, then (if it looks right) a user-approved
     deployment for manual ComfyUI spot checks of the updates so far.
     First preview (December 7): 0 aligned in every installed workspace;
     Drakness into Drakn Sisters would patch 229 in place and add 265.
     It showed deploy placing new `.json` files by the render subsection.
     Deployed December 7 after WFP3.P1/S1 (user-selected scope: Drakness
     into Drakn Sisters and Drakness): each 229 updated, 265 new, 2 staged
     held back; backups in `workflows/.sync/backup`. Re-preview: Drakn
     Sisters 494 aligned; Drakness (legacy full-replace layout) 494
     byte-identical to the repository. Old-named workflows remained installed
     until the December 7 cleanup recorded below.
     Follow-up December 7: the user approved deployment and cleanup previews
     for all five active workspaces. Deploys completed; tidy moved 30 files in
     Sovereign Females and 407 in Drakn Sisters, with zero remaining moves.
     Orphan cleanup moved 6,614 old-named workflows to backup across all five
     workspaces. Status reports current generated workflows aligned. The
     user manually accepted WFP0 source-move/placement/prefix behavior after a
     duplicate Drakness path was backed up and removed; its receipt and tidy
     preview were verified. No renders were run.
   - [x] WFP3.P1 Two separate paths (selected December 7): placement
     (workspace `.json`, repo shot/candidate/final copies, final images)
     uses source folders through `comfy_workflows.source_of`; only the render
     prefix carries a subsection. Stale `X_Head`/`X_Pose` template header
     labels were fixed in the same change (prompt headers only).
   - [x] WFP3.S1 Render-folder collisions (flat-full selected December 7):
     107 of 12,535 render folders were shared by more than one workflow (for
     example Prime, Prime Variant and Prime Ponytail Test, and
     `lingerie/Set`), and some labels were truncated (`Sarong-And`). One base
     keeps the family folder; every other workflow uses all its words after
     the shared start. A repository-wide check finds 0 shared render folders;
     1,187 workflow prefixes changed (prompts and placement unchanged).
   - [x] WFP3.C1 Reassess `_candidates`/`_final` (finals) and the remaining
     process consumers with the user: keep, simplify, or retire for now and
     revisit. They were adapted to source placement without redesign; do not
     add patch-work to keep a legacy piece alive. Reviewed as groups G1-G4 of
     [WFP2.L1](#wfp2l1-launcher-and-consumer-simplification-review-december-7).
     Decided December 7: retire finals entirely; keep protected
     shots/curated/test; removal itself is implementation work.
5. **Order:** naming function and tests -> generators/consumers -> validator
   and schema -> source renames/link rewrites/`output` removal -> regenerate
   and remove obsolete generated outputs. Run `bin\check.cmd` and targeted
   tests at each step. Workspace deployment, renders and commit/push remain
   separate approvals.

## Required review evidence

Before WFP1 closes, the user should be able to inspect:

1. The source-subtree selection and common workspace path model, including
   overlapping selections and newly added heroes or assemblies without
   per-file routing, and how flat repository storage stays independent from
   the source family.
2. The proposed treatment of old nested prompt paths and existing references,
   including collisions, one-time changes, history and rollback.
3. Add, move and rename behavior, including stable source identity, referenced
   source paths, unprovable predecessor association and safe treatment of old
   files that might be hand-made.
4. How automatic processing will work after enabling a scope, including
   restart/catch-up, dependency changes and explicit failure reporting.
5. Which code branches, duplicate mappings and commands can actually be
   retired after tracing stage, input, video, on-request and other consumers;
   no speculative deletion.
6. Inventory location, initial adoption, manual edits, transaction/recovery
   and concurrent-machine policy, with concrete classification and failure
   tests.
7. A staged route to workspace testing, with a separate preview and approval
   for each workspace and its recovery evidence.
8. The implementation phases, obsolete-logic removal ledger and observable
   progress, error and timing contract, including bounded baseline/comparison
   evidence and no success-shaped partial failure.
9. The reviewed animation move manifest, phase-zero verification and the
   planned paired-source acceptance cases for common discovery, workspace
   placement and output-prefix rules. Implementation proof belongs to later
   phases.

## Transfer ledger (2026-12-03)

User decisions from the Dec 3 consolidation Q&A (verbatim answers below).
"Closed" means closed by the user's decision, not implemented. Source plans
keep a one-line record per task pointing here; only this plan holds open
boxes for transferred work.

| Source | IDs | Disposition |
| --- | --- | --- |
| Manual prompts | P4, P5, P7, P8, P17, P21 | Done: `0_Edit` stage, pilot superseded by delivered slices, prompt standard, `1b_Experiments` retired, Female set relocated, ordering standard |
| Manual prompts | P1, P2, P3, P13, P14, P15, P16 | Closed: the manual draft migration is complete; drafts are no longer the target |
| Manual prompts | P6, PAR1-PAR7 | Dropped: render reviews of superseded pilots and content batches |
| Manual prompts | P22 (manual-source retirement; formerly P10) | Closed: `prompts/_edit` stays where it is; no archive task |
| Manual prompts | P9 | Merged into WFP5 |
| Manual prompts | P19 | Merged into WFP2 and WFP6 |
| Manual prompts | P20 | Dropped: per-workflow workspace selection is replaced by source-subtree selection; Sovereign Females is registered |
| Manual prompts | P11, P12 | Merged into WFP8, now execution EX1 |
| Workflow-placement sheet | WFP0-WFP7 | Moved unchanged into this plan |
| Priority reset spine | WF1 | Done: design, audit and this plan |
| Priority reset spine | WFE2 | Closed with the manual migration |
| Priority reset spine | WFR1, WFA1 | Merged into WFP6 |
| Priority reset spine | WFM1 | Delivered move; visual review dropped with PAR; Female input availability is part of WFI1 |
| Finals and MVP | I1, I2, 5b, per-card photo selection, `inputs pull`, identity-then-Prime/Bare | Merged into WFI1 |
| Finals and MVP | I3 | Merged into WFP6 |
| Finals and MVP | 6.3b, 6.5 | Merged into WFP5 |
| Finals and MVP | contact-sheet helper, `_curated`/`_test` rearrangement, Git LFS watch, 3.8, 8.6, 7.3, 8.5 | Dropped: optional ideas or one-off render checks; size or crop problems found later are bugs |
| Finals and MVP | 8.7, `docs/mvp` recheck | Moved to the [roadmap and MVP data plan](../../2026-10-12-roadmap-and-mvp-data.md) |
| CLI simplification | none open | Archived; its only residual was finals 6.3b/6.5 |
| Reference rendering | R44, R2, R4, R5, R7, R9, R10, R16, R33, R1c | Merged into WFP8, now execution EX1 |
| Reference rendering | R3, R6, R21, R27, R31, R35, R37, R40 | Dropped: reviews of October pilot runs under superseded rules |
| Reference rendering | R8, R11, R22, R23, R24, R28, R34, R36, R39 | Handed to the library stream through the [collaboration note](../../../collab/_archive/completed/2026-12-03-workflow-plan-consolidation/README.md) |

Context with a live home: Edit series decisions are in the
[art-data reference](../../../../data/art/README.md#edit-series-decisions-dec-1);
custom policies in the
[art-data reference](../../../../data/art/README.md#custom-policies-across-phases);
prompt structure in [prompt-structure.md](../../../art/prompt-structure.md);
source mapping in [prompt-migration-omissions.md](../../../art/prompt-migration-omissions.md);
target pipeline behavior in the [design](../../../design/art-workflow-generation.md).
Still-valid Nov 5 workspace scope: Female-first and generic-first homes,
named jobs on demand (WFP8), Sovereign Males deferred until selected, and no
blind reset of manual or curated files. Dated rollout receipts and raw
sources remain in the archived plans as history.

## Raw user direction

### December 6 WFP1 review - selected answers and clarifications

Coverage: WFP1 selected design; WFP2 residual inventory; WFP3 proposed
contract; WFP4/WFP5 generated cleanup/operations; WFP6 migration preview;
WFP7 separate workspace approval. Intermediate storage answers below were
superseded explicitly by the final flat-prompt selection.

```text
folder_move: Yes, the source .json moves in git are fine.  The generated prompts/workflows in git stay.  Destination workflow would follow the source rename and the new rules in place.
file_rename: Yes, the generated files would rename - that is a side effect, so we need to figure out the best approach for that which is not complex.  So detecting a rename vs. brand new file is important but not critical if it's overly complex.  We want to simplify the process and try to minimize churn, but renaming will ripple a little.
prompt_storage (intermediate): Keep the prompts the same as well - it's all about trying to keep things simple, unless there is a major reason to make an adjustment to intermediate files that are generated.
renamed_character_folder: Rename an entire folder would do a rename and should follow the same rules - unless I am not understanding.

inventory: Workspace-local manifest plus read-only aggregate; metadata portable with workspace
adoption_edits: Exact adoption preview later; preserve unrelated edits/inputs, block conflicts, verified backups for changes
rename_identity: Stable IDs independent of filenames; same-ID rename automatic; changed-ID association explicit, otherwise new plus retained old
references (intermediate): We might need to discuss this, but I like the concept of a stable-id that can attempt to track where things are at and assist as we rename or move - but if that's overly complex we can revisit.
conditions: I do want to make sure that I don't conflate any backwards compatibility and complicate the system.  If I rename and we can't track that easily - we just need to be able to audit for files that don't match up that are deployed and I can manually deal with exceptions.  Just keep things simple as much as possible.

reference_contract: Small stable-ID lookup option; keep paths; report broken legacy references; no aliases/history/fuzzy matching
enablement_and_retirement: Separate per-workspace enablement; proven managed moves reconcile; removal/unknown candidates audit-only
rollout_and_removal: Fixtures first; Angel Primes preview first; separate approval per workspace; traced placement-only removal, command removals reviewed separately
conditions: If as part of this work we shoudl make sure generated filenames align to the workflow names and not try to keep legacy name mappings either and after each generation the directories do not have old orphans and would be removed and we retain history in git.  Just want to make sure that aspect of generated names aligns to the filenames of the workflow so we don't have a complete naming abstraction.  It's just the hierarchy of the directory that we don't replicate in generated workflows.  So, yes a rename would result in automatically cleaning up older files if we can't do a rename as well.  Think of the generated directories as disposable and we're only storing in git as we work on the framework.  Eventually, I will remove them from git and gitignore them.  That's the long term goal.

canonical_naming: I want a consistent name generator that does include the engine used for the workflows, but I don't know the prompts have that.  It's only if we have a specific engine prompt change we'd worry about the prompt filenames, but the engine for Qwen vs FireRed logic should stay.  I think we can make it consistent and I just need to see the final preview of all the decisions, so I can agree on a consistent approach now.
generated_cleanup: Complete valid scope: exact generated-set cleanup; partial/invalid scans cannot remove siblings; manual/reference outputs retained until explicitly migrated

naming_preview: Accept illustrated source-word formatter; shared engine-neutral prompts, engine-qualified workflows
trigger: Manual coordinator first; opt-in watcher is final target after separate enablement
changes: I don't know what you mean about the preview?  Basically the preview should show me the source file, intermediate filenames as well as the final files - call out orphans and some of the ones like the 2 for Angelica that we do protect and keep.  We do want intelligent renames to happen, but not at extensive costs and if the orphans can be removed, we can discuss the preview results.  If that makes sense - trying to keep the rules simple and yet handle just a few scenarios where I manually create files for certain scenarios that I must do that.

storage: Flat prompts once under reviewed migration; thereafter family moves never move intermediates

wfp1_signoff: I approve, but we need to ensure we get a sample representation document written up that shows the examples as well.  I believe we're good, but also want to make sure that we analyze all the decisions to make sure we are keeping the simple approach for source-driven as the key rule and not requiring manual mapping by default and it's only handling specific exceptions.  Hope that makes sense.
```

### Dec 3 plan consolidation request - verbatim chat

```text
Does it make sense to start up a new plan for this work instead of holding it in the larger and older plan for the art?  We've really completed moving all the manual art files in - from my perspective and moved onto a better approach to managing the art structure and deployment aspects.  I feel like closing out the other plan and making a new plan would be better in the long run.  I'd want to review all the older plans related to the templates, art, workflow generation and such - audit them, _archive them where we are done or know that their tasks or direction is not in alignment with this work.  Sorry for distraction, but cleaning up the docs/plans related to this work is important.  Let me know if that makes sense or what you recommend doing.
```

Follow-up scope answer: "only things related to the workflow generation are
what we need - the other agent is working on all library related plans and
hopefully those will get the same treatment as what we're doing."

### Dec 3 consolidation Q&A - verbatim chat and form answers

```text
I agree with the decisions - but let's go through Q&A to make sure we're on same page, when asking a question make sure the context is solid and why you recommend an option so I don't have to ask a qualifying question back.
```

Workflow queue arrangement (form answer):

```text
Yes, one shared execution spine and it should be new one and not an old one.  If we pull in work that is related to this work from another, that's fine.  But the goal is to archive all old plans and only have 1 active plan for this work.  But we should ask if unfinished work is part of this plan or part of another plan.  We may need to update guidance docs as what I have found is having so many active plans that cross-the-same boundaries is causing major issue in actually closing out work.  Does that make sense or did I mis-understand the question.
```

```text
Ok - so I think part of the issue is having a single TODO list?  Is that the spine we're talking about?
```

```text
Ok - so that was supposed to be a one-time priority reset to re-align how things worked and not a long living document and what happened was things spurred off into many unclosable plans, where ideas formed new plans without closing old plans and our process has gotten messed up.  So - what I was hoping here was to focus on the creation of so many workflow, template, etc... plans and start to consolidate on the vision forward and close out plans and tasks we are no longer needing or have been done and if we need a new plan for work not part of the scope of our specific plan for the workflow structure efforts, we might consolidate old plans to reduce the number of workflow/template/generation commands.
```

Form answers to Questions 1-7, as recorded (field: value):

```text
Q1 plans: manual, cli, finals, reference, spine-wf
Q2 close: P1, P2, P3, P13, P14, P15, P16, WFE2
Q3 approve: true; changes: (blank)
Q4 par: drop-all; p10: close-leave-folder
Q5 a_inputs: merge-one; rest: true; changes: (blank)
Q6 direction: We'll keep the on-demand rendering as part of phase 8.  There's also some changes I want to align on names of workflows, output, etc... it should align to how we're forming up the naming structure in this work, but would have a separate top-level folder for it's "rendering" instead of image id's in names.  But we can flesh those things out in at the beginning of phase 8 .
Q6 group_a: Yes, via a collab note - but we may need a new plan for that so the collab note isn't the plan.  Or if it's short enough in a collab note that's fine.
Q6 group_c: true
Q7 focus: WFP0-WFP1; guidance: true; timing: pull-then-apply
```

### Dec 4 Edit-series tuning - verbatim chat

Coverage: WFC1 and WFC2 above.

```text
I do think the face-policy is one I definitely would want to put in place and I'd want a re-usable base one that is similar to preserve that is currently used - which I did edit because the hairstyle wasn't always coming through as well.  But that can be for another day - unless you feel like that's a quick addition before we get to the source-driven workflow portion?  You can help me decide on what makes the most sense.  Both are important to me equally.
```

```text
Yeah - that face policy was one thing I was going to circle back on in the edits as some are not keeping the expression for edit-background and edit-cleanup, so I just updated the other one to include more information as a "patch" to see if it actually worked - knowing I probably messed up other places.  Thanks for catching that as I probably would have forgotten to figure out how to fix it up in those edits.  Basically with edit-background and cleanup - we're trying to keep as much of the original person in place, except where we apply specific character attributes, like hair, eyes, bust, body, etc... and I know there are some inconsistencies in the templates for the edit-series in terms of what they do -- and that's what I was going to spend time on after we get all this other work done.  Fine tuning edit series for the standard workflows in edit as well as the custom versions.  Does that make sense?
```

```text
One thing this is showing me is that at some point the work to edit the .json files might require an editor that handles most of these things for someone to ensure the underlying schema is correct for any type of .json art editing.  That's down the road after we get this going as I always have your support - but if someone else joins - managing the .json data is quite an effort.
```

### Dec 2 deployed workflow structure - verbatim feedback and chat

Coverage: WFP0-WFP7 above. Copied from the archived manual prompts plan;
this plan is now the primary copy.

#### Source: `feedback/deployed_workflow_structure.md`

```text
# Deployed Workflow Structure

We need to audit the deployed workflow structure to ensure it aligns with our intended design and operational requirements.  We spent time to fix up the location of the .json files in the data/art for the sets, but the mapping for a few things being deployed aren't in alignment with the work we did to deploy and some older/residual files are in place. This audit will help us identify discrepancies, remove outdated files, and ensure that the deployed structure accurately reflects our intended organization and workflow.

## Audit Steps

1. **Review Deployed Files**: Examine the current deployed files and their locations to identify any discrepancies with the intended structure.
2. **Compare with Intended Structure**: Cross-check the deployed structure against the intended organization and workflow to spot misalignments.
3. **Identify Outdated Files**: Look for older or residual files that are no longer relevant and should be removed.
4. **Update Mappings**: Correct any mappings that are not in alignment with the deployed structure.
5. **Document Changes**: Keep a record of the changes made during the audit for future reference and accountability.
6. **Verify Deployment**: After making adjustments, verify that the deployed structure now accurately reflects the intended organization and workflow.

## Specific Issues

- 2_Bare/base is still deployed to 2_Bare/bare-base
- I manually deleted 2_Bare/neutral-base for Angelica - but it exists in Azaline and others alongside 2_Bare/neutral
- 2_Bare/neutral has some files for FireRed in 3G, 3R, and Crouch subdirectories
- 3_Footwear has some files directly there and other files in 3_Footwear/barefoot and 3_Footwear/heels and based on the .json files all should be in either barefoot or heels
- 4_Outfits has several issues that do not align to the data/art ... I'll let you sort them out.
- There could be more examples, but these are the ones I was checking in 1_Alpha and it's indicative of the types of discrepancies we might encounter in other phases as well.

## Notes

- You can start by auditing the Angel Primes workspace for where the workflow .json files are in contrast to the original intended structure and re-organization we did in the data/art for the angel primes set.  Pay close attention to any discrepancies and make note of any outdated or misaligned files that need to be addressed.

I understand that the data/art structure doesn't directly imply where the final generated workflow will land, but that's something we need to figure out if we can simplify and reduce mapping and ensure a more streamlined deployment process.  That would mean, that by default we align to the structure of a new .json file and it's intended directory structure and only have some sort of mapping as an exception.  It seems like it's more the rule to map things than an exception.

Basically the audit should review both the output that was delivered along with the actual code and how it determines the structure for where the workflow lands.

I want that audit, analysis done - no changes, just the audit and you can recommend simplifications or adaptations.  Just don't change anything.  Maybe we put more structure into where the generated workflow files land and reduce the need for extensive mapping.  Today they land in a flat directory structure during generation, but preserving the original structure of the data/art might reduce any mapping required and simplify the process.

- Focus on understanding the current mapping logic and how it affects the final deployment structure.
- Identify areas where the mapping can be simplified or eliminated by preserving the original directory structure.
- Pay attention to any inconsistencies between the intended structure and the deployed structure, and document them thoroughly.
- Consider the impact of any proposed changes on the overall workflow and deployment process, ensuring that simplifications do not introduce new issues.

Essentially, then if I drop in a new .json file into the data/art for any _set, it will automatically follow the intended directory structure and reduce the need for additional mapping, assuming the deployment process respects the original structure.  The names of the files can change during the process, but the structure would remain in tact and not require additional steps.

That's one approach - another is a more dynamic approach that would still support a flatter generated structure, but then rely on the data/art structure for the placement during deployment or a pre-generated manifest for the deployment from generation which indicates more dynamically where things should go.

Maybe there is a third that simpler and still is much more dynamic in terms of the structure.

## Orphans

Given we have also moved things around, sometimes there are orphans that are existing in the workspace and we also would need to start to clean-up those files as part of the process.  Sometimes, I might have one dropped there by hand, so we'd need to carefully distinguish between intentional and unintentional orphans and handle them accordingly.  

I don't have a specific approach in mind, but as part of the audit we'll need to address that and then think about orphan clean-up while not disrupting intentional files that might co-exist in the same workflow directory.  I don't know what this truly means at this point - but knowing just how many orphans there are will help me with an approach.  I don't want it to be overcomplicated process.
```

#### Subsequent user clarifications

```text
The two angelica Alpha_2_Bare are fine - but the neutral base are true orphans for clean-up.  Also note - we're only looking at the Angel workspace - this problem exists in other workspaces.  ... now, in terms of the solution, do any of them offer an ability to simplify steps in the process and potentially eliminate translation or mappings and allow some code or steps to be removed?  Or do the all still require the same steps in the flow?  I want that included as a way to look at potential benefits of code maintenance based on the solution as well as consequence for long term adjustment or re-adjustment of the source .json files - but in my ideal world ... adding a new .json file into data/art (if valid) should produce a prompt, workflow and be able for automatic deployment and not require additional work or steps to run.  It seems like this is a complication in todays generation pipeline.

Could we use the source folder for the data/art as the authority, but still support a dynamic new file that automatcally flows all the way through without anything else done - ultimately, the simplicity of not keeping things flat for generated files is fine as long as it's all automatic and dynamically handled when new files are dopped into place and doesn't require an in-direction that isn't based on the source location.

What I was asking is if we can keep the flat structures for prompts and workflows. The reasion is that since they are stored in git and shfiting them around just because I am changing the source .json in a data/set to help the final destination would likely cause deletes and re-adds in git (which I think is why things ended up the way they are in the first place) and we'd lose history on generated files since we would add new and delete old instead of keeping them flat.  But the problem was the choice of what was used for the deployment location.  In the early, early days - those were aligned by hand, in terms of the logic - but with growth of the data/set, we need to evolve and adapt.

Please update the document and include that as my preference from the audit.  Then we need a docs/plan and potentially updating docs/design or any other documentation that aligns with how the internals of the generation process work.  The priority is on a) dynamic support for data/art for new files, moved files, renamed files and the placement in the workspace aligns to those principles.  b) maintaining the flattened generated files for simplicity of structural changes that might happen, although renames will be an issue - but I can deal with any loss of history if automatic detection is not possible.  c) simplifying anything in the process as we do the work, if we find steps to reduce or consolidate or obsolete.  Once you have the documentation ready, I can review and we can think about next steps to get this done so the workspaces can get organized properly for me to actually test things.

How confident are you in the plans and have you done enough discovery of the code to know what you need to do to stay aligned to the approach?  I would want some level of automatic replacement for files we know we're processing - but in the case of finding something like the 2 examples I do want to keep, we would report that.  I hope that makes sense in trying to handle when I do move or renamed files and not leaving behind so many orphans.  If that's complicated and I must refrain from saving or dropping files into the location where we deploy files - I could accept that and focus on using my zz_ locations - it's just much less convenient.  So I guess it depends on whether or not we are tracking what we are deploying each time in manifests to detect for those types of moves and even understanding when a new data/art .json file is added that didn't exist before.  A master mainfest of what is currently deployed vs. tracing historical could prove useful.

Please work on the next steps to flesh out the design to a point where we are very confident in starting the coding process.  I'll return tomorrow and we can then decide on any open questions or agree to move forward.

What I'd like to see is that with a workspace we just assign higher level sets of workflows to publish - like the one for Drakness should just worry about the higher level folder that is deployed and it takes all the workflows in that area of the _set instead of listing out all the workflows in that workspace.  Would that also be a simplification we could do as part of this work?  Basically it just allows me to have a unique workspace for a single character if I choose, but I don't need ability to specific different workflows for that character in that workspace.  That was an over-engieering body of work.

That's exactly what I want to get into the design - simplification of all the pieces that organically grew and make it difficult to just drop in a new .json files into a _set and have it automatically deploy to which ever workspaces that hero is tied to.

Yes, that's exactly what I want - whatever the structure of the source .json files is - that's how things are deployed and we never need this workspace and workflow specific logic and it can be removed entirely and clean-up the files that are storing it as part of the work.  I'm also thinking the plan and design need to break into phases for implementation and we'd also want to ensure that proper logging, console output and even some performance metrics and timings are in place around any key areas that may take time.

I see the data/animation needs the same approach and that means we need to re-organize the data/animation _sets appropriately as part of the work.  Don't make an exception to the rule - force me to organize the source animation .json files the same way we do with the data/art it should be 100% consistent in how they are processed and deployed.  Same with the saveimage prefix and everything - same rules for data/art and data/animation.  So we'll need a phase 0 to stop and organize the video's into the proper structure of the .json files in data/animation ... that's what I want 100% consistency between the two.
```

### December 6 naming standard answers - summarized, not verbatim

The user answered four structured questions. The form text was not retained
in session history, so this is a faithful summary rather than the original
wording. Coverage: WFP3 standard rules 1-8 in the design.

- Identity: keep it simple; rename source JSON to fit the standard rather
  than an abstraction that masks naming problems.
- Phase: keep the phase in generated names; like the engine, it is absent
  from the JSON filename but matters in rendered filenames reused as inputs.
- Subsections: output locations keep subsections; every workflow needs a
  convention-following subdirectory; retain and enhance subsection logic.
- FireRed: Qwen and FireRed should both be available in certain phases,
  such as `1_Alpha`, for comparison; by convention, with no mapping file.

### December 6 naming defaults follow-up - verbatim chat

Coverage: WFP3 standard rules 6 and 8; `output`/input discussion pending.

```text
1.  I think that's fine.  2.  The every folder needs a subdirectory applies when the subsection logic drove it or not.  So it's possible the base workflow would have images in the main folder and the others have sub directories.  I hope I answered that properly, if it's not clear  - ask again.  3.  We can drop the FireRed ones in studies, layers and wardrobe for now - we may configure that later, but fine to drop.  4.  I don't know what that is referring to.  We need more explanation and discussion.  5.  I'm unclear on that as well and where the input comes.  Maybe there is something in the original names of files we need to fix up with the _Input ... it's likely that those fixtures to try to force some connection in how the images would flow need to be re-assessed as it's not an automatic pick because we don't konw what specific input image we will use in a workflow.  If I understand what this is asking.  This may be an area I did not know was trying to exist and isn't working anyway.
```

### December 6 output/input answers - verbatim form

Coverage: WFP3 rules 7 and 8; schema removal of `output` approved for WFP3.

```text
output_field=You can adjust the schema - that was one of the manual things that we put in place that I am trying to avoid - so that's a good place for simplification to make sure things are flowing through without any manual intervention.  It was necessary long ago, but this new system is more dynamic and source-drien., input_prefill=folder_only, prime_input_files=rename, notes=
```

### December 6 WFP3 slice approval - verbatim chat

Coverage: WFP3 contract slice items 1-5 above.

```text
1.  Yes, remove.  2.  I don't understand, but however we need to make the automation flow and link things up is important, without assuming which image might be referenced.  3.  Yes, clean-up legay items in the workspaces.json to get it more concise.  4.  Yes, I agree with a single place for naming.  5.  Get rid of output and we'll work to get it done.  Nothing is production so a cutover is just us working to get it right until it's working.
```

### December 7 consumer review - verbatim chat and form answers

Coverage: WFP3 slice steps 2-4 and the consumer review recorded in the
[design](../../../design/art-workflow-generation.md).

```text
Let's move onto step 2 and step 3 remove the output settings and let's discuss what the purpose is of the consumers as we might not need all of that, but we need to re-review each one, what it's purpose is in the entire flow and then define next steps.
```

```text
finals=keep-reset, audits=true, prime_compare=retire, retire_migrations=true, reference_execution=Freeze it for now - we need to revisit the entire naming and how the process works, so that's a TODO for another day, scaffolders=launchers-only, source_image=true, notes=As you know - the goal is simplification and it seems like we're doing a great job so far, so keep up the good work and then let's discuss what's next in the process and steps to continue on the path to done - without getting distracted or over-engineering solutions along the way.  Keep re-checking if we're staying on track, keeping with simplification goals and retiring things we no longer need.
```

December 7 follow-up form (legacy X_Pose input code, bound/dragon X_Pose
cards, `Alpha_2_Bare_Skin` slot, next step):

```text
legacy_apose=remove, xpose_heroes=migrate, bare_skin=true, next_step=deploy-preview, notes=If the deploy preview looks good - I would like to deploy and run a few manual spot checks in ComfyUI for the updates so far.
```

December 7 deploy-preview form and follow-up (WFP3.P1, WFP3.S1, WFP3.D1):

```text
subsection_fix=I want to make sure we didn't conflate the subsection with the actual location the workflow .json is deployed to.  That is supposed to be for where the output files are generated to when running the comfyui workflow, but the location of the workflow .json files should mirror the source-driven workflow location hierarchy.  So we need to ensure that rule is clarified and I might have missed that when trying to explain what subsection is for vs. the location where the workflows are deployed to in the workspace.  , deploy_scope=See previous answer and then we can re-discuss, notes=
```

```text
Let's make sure we have a clean-and-clear separation between the location of the workflow .json path and the prefix and the only place the subsection should show up is in the prefix -- just making sure we're not mis-matching or patching things in various locations.  Ideally, we figure those things out up front when we get the names and we have two separate paths and we use them consistently through the process.  Make sense?
```

December 7 subsection-fix and deploy form (WFP3.S1, WFP3.D1, WFP3.C1):

```text
subsection_fix=flat-full, deploy_scope=drakness-both,
notes=This is just an observation - don't let it distract from finishing this and getting it right - but If there are complications with _candidate and _final we can discuss any questions as I am unclear whether or not those pieces represent what we want in the long run - they were added early on and with all these path updates and source-driven aspects we may need to adjust things related to those pieces.  If you feel like what you are doing holds together properly, that's fine - if we're making more patch-work just to figure those out, we can discuss.
Again, the purpose is to simplify how things are working and some older/legacy things always need re-assessment as we find them.  Again, I want to emphasize on trying to simplify things and not band-aid something that was legacy and might need more discussion and whether we retire it for now and revisit it later on.  Same with all the consumers of the process - which we have likely forgotten about as this is taking longer to work through than I expected.
```

### December 6 clean-slate standard - verbatim chat

Coverage: WFP3 new standard and semantic/reference contract; WFP6 reviewed
source/generated cutover and removal scope. Historical continuity is optional,
not an authority to reset Git history or delete protected workspace content.

```text
If we have to do a reset as we do the naming, I am ok if we lose some history of items.  I want to define a new path forward and new standard and if that means losing things in order to keep things streamlined and simple that's fine - interms of what is in git and we can clean-up and remove.  What I want is to ensure that we align on the path that however we rename the .json files it drives things forward.  So, if we need to rename more .json files to align to what we want and lose history, again - that's fine.  The point is that once we establish a new standard, then we'll worry about future state.  So, if the standard is missing something major we deal with it.  Nothing has actually been published or is production workflows - it's all still in ideation phase, so again.  I don't want to overcomplicate things and try to keep all the history - that's how it became the tangled web it is today.
```

### December 7 nested source folder decision - verbatim

Coverage: WFP2 content-reference audit scope and WFP3/WFP4 nested-folder
contract and validation gate.

````text
reference_scope=full-content-closure, notes=As we do this, ensure that any actions take are working towards simplification aspects we are driving at and don't try to band-aid or patch something that might need discussion as you find anything that sticks out. Please proceed.

folder_rule=required-prefix-extra-subdirs, notes=As long as this is truly in alignment with all the source-driven workflow and the direction, then yes, that's the right call on how to handle it so that we don't reject things that are actually working as designed now and we don't have other manual mappings being put in place that end-up stale if we move a .json file around and it results in changes to the paths.
````

### December 7 launcher and consumer review request - verbatim chat

Coverage: WFP2.L1 review table and decision groups G1-G8; deferred
execution-automation plan recorded under WFP2.L1.

````text
It seems like we also had some plans to retire various consumers and address issues - I guess that's the question on whether or not that was part of the audit or if we skipped over that as we might not have written down all of what we had found in the prior scans of the code base as a whole and looking for things to retire to simplify the code and all sorts of .cmd files that are no longer necessary.  Is that still part of the plan?

Let's get that review part of WFP2 and do the deep analysis, write it all down so we can decide what to do - you can make prelim recommendations and we can work through things one at a time or in small groups, just so we focus on the simplification, retirement of legacy items and cleaning up the process end-to-end.  Eventually, I want to write up a brand new plan for working on the automatic execution of workflows (but I want to treat that as separate from generation) because some files are focused on executing the comfyui workflows - not just generating and deploying.
````

### December 7 WFP2.L1 G1 launcher answers - verbatim form

Coverage: WFP2.L1 G1 selections; WFP5 no-argument incremental `refresh`
requirement.

<!-- markdownlint-disable MD013 -->
````text
refresh_fold=Fold into one and I want to keep things simple also - so if we just run a launcher without parameters that it defaults to what we want.  If there are some simple launchers that can sit on top of the primary launcher with a default set of presets for simple things that's fine as well - the entire point is to keep things simple so a human like myself isn't confused on what to run.  Make sense?, make_update=retire-update, deploy_forwarders=retire, reconcile_fold=fold, status_fold=fold, fork=keep, notes=Ultimately the goal is to simplify working with generated workflows and in an ideal world - it's intelligent enough that if I just make an update to a single .json file and run a simple command across - it would only do what is necessary across all workspaces.  Meaning, I just have one simple launcher that does everything and would stop if there are conflicts or issues - but a simple and standard set of defaults that covers all active workspaces.  If I want to run sub-sets and such, those would be optional things I provide and you and I can leverage together, but if I run it manually in a terminal window - I need it simple.
````

<!-- markdownlint-enable MD013 -->

### December 7 WFP2.L1 G2/G3 capture and finals answers - verbatim form

Coverage: WFP2.L1 G2 and G3 selections; WFP3.C1 decision.

````text
pull_forwarders=I may still work on zz_ items as we work through things and want them pulled back, so as long as there is a simple way to do that - I am fine with retiring things we are not using any more and if we need something for that piece we can bring back later.  , protected_stores=keep, finals_sort=retire, finals_execution=retire-all, notes=Again - our goal is simplification in all the complexity that was added over time.  The fact hwe have a very large comfyui source file is an indicator that we might not have things as simple as we would like - so, if there ends up being code within that we can retire that's a first solid step.    We're basically cleaning-house at this point to get to a solid baseline for what we actually need, run and use on a daily basis.
````

### December 7 WFP2.L1 G4/G5 inputs, migrations and scaffolder answers - verbatim form

Coverage: WFP2.L1 G4 and G5 selections.

````text
inputs_denoise_sync=retire, migrations=retire, notes=Love the simplification and retirement!  As always, when we're doing the work - take a step back and ensure what we're doing will re-align to the goals and we can continue the simplification efforts, but not make things more difficult for a human to use in the long run.  It's a balance of when to have present launchers vs. a single launcher that then requires a human to remember all the arguments.  So it's a fine balance we might need.  But scaling back and adding things incrementally when we need them - is probably best to get things cleaned up., scaffolders=keep
````

### December 7 WFP2.L1 G6-G8 answers - verbatim form

Coverage: WFP2.L1 G6, G7 (WFP3.R1) and G8 selections.

````text
audit_forwarders=retire, config_keys=remove-dead-verify-rest, notes=, reference_modules=retire
````

### December 8 step-back review - verbatim chat and form answers

Coverage: the December 8 step-back review, topics A+B.

<!-- markdownlint-disable MD013 -->

````text
Ok - so now a step-back point to re-assess where we are with the plans and are we still staying on track and what is actually next.  What is the state of the worspaces, what other complexities exist we need to discuss or retire, what else is on the list and are we still staying aligned to the plans and goals for the source-driven workflow and not getting off track on it all.  The goal is simplification and driving things automatically based on the names and removing any mapping or complex pieces that had to be setup to get things to work.  We will deal with the running of workflows in our separate plan - so what else remains related to the generation, publish, pull, etc... it's even possible that if the code around the zz_ items to pull is complicated we can discuss refactoring or simplifying that as well.  Everything related to workflow generation and storing them in git is on the table at this point.  All things to re-review.

topic=Let's discuss them all in sequence and capture the plans for each., notes=

classes=I think there are only 2 kinds of workflows generated and manual (or maybe there is a better name) to represent whether I am manually creating/updating or working on tweaks that I might eventually bring back to the .json files.  Anything that there are a couple patterns - if I save one in the root it's something I am playing with and want to keep for some reason, but it need not be stored.  If it's in a zz_ directory, I want it saved in the repo in a respective location.  But we don't need all different kinds to accomplish this.  So, yes simplifying how it works and making things consistent would be best., kept_home=workspace, prefix=Let's discuss the impact of the two options, edited_generated=report, retire=fork, pull_flag, pull_force, I don't understand what 2 and 5 would imply, but I know the others can be retired.  I don't want to lose any zz_curated or zz_shots in this refactoring., notes=We can discuss additional questions base don my answers - the goal is to simplfy and not get off track, so let's keep focus on all of that.

deleted=mirror, name=custom, notes=I like the custom name - it implies I did something by hand, so that's a good type name, prefix=I think I would want them re-written to a separate folder, but I am also unclear on what the implication is to this., retire_more=name_prefixes, shot_conflict

notes=Not sure on the question - need more background details, rule=workspace

choice=workflows_now, notes=I think that if we ignore the workflows for now, that's a step forward.  When we ignore will that clean-up git for those files or is that something separate we need to do.

accept=inputs_rule, merge_roles, merge_engines, retire_exclude_heroes, retire_exclude, retire_skip, retire_reference, text_to_sources, I agree with all of these, notes=Seems like a lot of good "clean-up" work!

choice=I don't know what this means - we need more details on what implications are, but I do want to reduce all the parameters to make things simpler, notes=

choice=recommended, notes=

accept=prompts_merge, backup_status, notes=

accept=firered_normal, delete_sync, archive_handcrafted, archive_rest, prompts_archive, folder_case, staged_wording, notes=

notes=As we do this work, let's make sure we're not getting off track on the goals for the source-driven workflow and pulling in too many other items.  If we need to re-review all items tied to the initial goal, let's make sure we're gotten that done.  We've opened things up a bit with discovery along the way and maybe some work needs to be written to a hand-off and started in another chat as well.  , order=as_proposed, rescope=yes, start=true
````

### December 8 input-default review - recorded form answer

The retained session summary records the user's selection as `preserve`; the
full form turn was not retained verbatim in this context.

```text
preserve
```

### December 8 scope and publication clarification - verbatim chat

```text
You can include my work in the commits and any regeneration and publish we do - it's all part of working things out.  Also, if what we're doing continues to be complex - we can always retire this and deal with it when I figure out a much cleaner and future state for this aspect.  It's somewhat of a side-bar from the source-driven workflow process.  If you have solved it already and it's not a tangled mess, that's fine.  Just trying to let you know I want to try to manage scope creep while still cleaning things up.
```

### December 8 footwear and closeout direction - verbatim chat and form

```text
What is next so we can close out all remaining things that make sense and ensure that we re-generate and republish all the workflows.  I do have an issue that I need to discuss with you about the 3_Footwear flows - but I do need to regenerated and re-published with my change so I can test that ... but again, I don't want to distract you from closing out the source-driven work and if we find other things that end up being too complex, we'll defer them to a new hand-off and chat.

We probably need to stop calling things -auditions as well - if that's kept internally in the scaffolding somewhere, as that might be added complexity of what actually exists within the scaffolding where it's tracking all sorts of legacy things we were "trying" before we settled on what we have.  Consequently in the scaffolding the 4_Outfits are lacking additional simple outfits to apply at the 1_Prime phase in many cases.  I think the sovereign-females has a bunch there, but looks like for sisters and angels it's lacking at least some variety.  These types of issues seem to crop up all the time and we do get distracted from the goal of our work ... so sorry we are dealing with these things mid-flight.

footwear_fix=generator, sequence=recommended, footwear_issue=The template I am using isn't actually the right one - but the other one was causing issues, so I thought it should be an easy swap to this other template so that footwear was emphasized up front and we didn't change the outfit.  It should be focused on the footwear.  So however we do this, I don't want to change the .json data and want to adjust the template or the generator or both - whichever makes the most sense.  This template is no longer used and if we get it working right, probably also need a better name, but that's fine for now.

auditions=which 10 files are you referring to - I want to keep the 1_Alpha/3_Footwear barefoot and heels so it's actually working properly.  If it was classified as an -audition at some point that was probably because we were adding things into 1_Alpha and not sure if we'd keep them.  Does that answer it properly.?  Ultimately, I know I need the footwear ones to work and not force an outfit change, but ensure all the character attributes are included.  The previous template used was forcing the outfit change and the footwaear was not cming through for some reason., order=footwear_first
```

### December 8 WFP2/Slice 5 continuation - preserved chat

Coverage: WFP2 inventory closure, WFP5 custom mirror, and the next combined
generation/deployment verification.

```text
Can we finish WFP2 and for Slice 5 - I don't want to completely lose the pull of zz_ files, just simplify.  But let's work on the remaining peices to close this work out completely.

I also had to reduce the pose working for the one .json file - so at some point we can regen and deploy, when we're testing other things as well.
```

The retained session context records these exact selected option labels;
the complete original form payload is not available here:

```text
Mirror all 242 current zz_ files per workspace; preserve unmatched legacy versions in _custom/_archive/legacy-stores; retire old stores after verification

Use the selected per-workspace _custom output folder, with verified backup before updating each workspace workflow
```
