# Shared base sets for art sources: design draft

**Status:** ideation draft with a working prototype, December 9, 2026. No
plan exists yet; the prototype below covers phases 0 to 3 in a new
`sovereign-test` set only. The intended order is analysis, then
design review, then an iteratively written plan. The
[art-data reference](../../data/art/README.md) and
[workflow runbook](../../workflows/README.md) describe current behavior; the
[source-driven art pipeline plan](../plans/2026-12-03-source-driven-art-pipeline.md)
remains the active workflow plan and is not changed by this draft.

## Problem

Every hero carries its own physical copy of nearly every source recipe.
Scaffold scripts stamp those copies out, so a new standard recipe (for
example, a second Background Custom variant) reaches other heroes only when
a scaffold learns it. The copies have drifted apart, and outfit variations
multiply the copies further. The source-driven work made generation follow
the sources; this design asks the sources themselves to stop repeating.

## Evidence (read-only scan, December 9)

A one-off scan of `data/art/_sets` grouped files that have a `heroArt` by
phase and by recipe name with the hero slug removed. The numbers are
indicative. The planned analysis must re-measure them with a tested script.

- There are 10,875 hero source files for 56 heroes.
- 7,868 share a recipe name with at least five heroes. Only 2,653 of those
  are identical after replacing the hero slug and hero-owned paths.
- Within each set, ignoring per-hero look slots (`wearing`, `jewelry`,
  `legs_feet`, `makeup`, `headwear`, `holding`, `back`, `effects`,
  `expression`), the following share one recipe:

  | Phase | Same recipe within set | Fit |
  | --- | --- | --- |
  | 3_Layers | 519 / 519 | full |
  | 6_Finish | 68 / 68 | full |
  | 2_Studies | 1,530 / 1,728 | high |
  | 0_Edit | 1,166 / 1,364 | high |
  | 4_Wardrobe | 1,244 / 1,693 | medium |
  | 5_Scenes | 314 / 1,170 | low |
  | 1_Alpha | 88 / 1,326 | low; mostly hero-specific poses and outfits |

- Fields that vary most within shared recipe names, counted by affected
  files: `components` (4,192), `wearing` (3,179), `jewelry` (1,738),
  `legs_feet` (1,500), `effects` (1,278), `template` (1,051) and
  `poseSource` (1,022). Whether each difference is intent or drift is not
  yet known.
- Nine `tools/generators/scaffold_*.py` scripts (about 2,000 lines) create
  these copies. `data/art/_kits/*.json` are per-hero wardrobe choice lists
  that only scaffolds and audits read.
- Hero identity files do not state sex. `scaffold_edit.character_sources`
  infers it: `art.physique.bust` means female, `chest` means male.
- The prompt generator already resolves `extends` with `{{BASE}}` and fills
  `{{TOKEN}}` slots from the hero.

## Analysis results: field classification and membership (December 9)

Method: `tmp\base_set_analysis.py` (scratch, read-only) groups the 44 human
heroes' source files by sex and by recipe path with the hero removed, then
compares every field. A difference is *by-set* when each set agrees
internally, an *outlier* when one or two heroes differ from a 60% majority,
and a *split* otherwise. Promote the script to a tested tool before any
plan depends on it.

**Membership.** There are 44 human heroes: 22 female (11 Angel Primes,
10 Drakn Sisters, generic female) and 22 male (11 Angel Primes,
10 Drakn Bound, generic male). Drakn Bound are human males (`chest`
physique), not a non-human set. Elder Dragons are the only non-human hero
set. Sex comes from `physique` (`bust` or `chest`) for every hero.

| Phase | Sex | Recipes | Shared content | Main finding |
| --- | --- | --- | --- | --- |
| 0_Edit | F | 45 | 21 heroes identical | Only the generic female differs (test subject: notebook, own policies) |
| 0_Edit | M | 42 | 11 Angel males identical | Generic male and Drakn Bound have no Edit at all |
| 1_Alpha | F | 800 | 54 core recipes | 641 outfit-proof recipes on 3 heroes; one `body` field differs |
| 1_Alpha | M | 13 | identical except Angelo | Drakn Bound have only `alpha-prime` |
| 2_Studies | F/M | 158 / 92 | content identical | Coverage patchy by design (catalog rotation) |
| 3_Layers | F/M | 45 / 17 | content identical | Coverage patchy by design (catalog rotation) |
| 4_Wardrobe | F/M | 327 / 98 | mixed | Character fields vary across many heroes |
| 5_Scenes | F/M | 164 / 89 | low | Pose, background, expression vary per hero |

Findings:

- **Phases 0–3 are consistent by sex, as expected.** No field in 2_Studies
  or 3_Layers differs between heroes except a few Angelo `underlayer` and
  two male layer `name` values. In 0_Edit and 1_Alpha the differences
  trace to test subjects: the generic female, Angelica and Angelo.
- **Two drifts come from incomplete rollout.** The ordered Prime
  (`alpha-prime-ordered*`) and `edit-enhance-pose` use the newer
  `keyDetails` style for Angelica and the sisters, but 10 Angel females keep
  the older preserve fields. These are normalization candidates and would
  change those prompts.
- **Set-level values are real.** Drakn Sisters wear hero-owned celestial
  armor (`heroes/drakn-sisters/<hero>/armor/...`) where Angels use the shared
  `wardrobe/armor/celestial/angelic-*`. A base recipe needs a per-set or
  per-hero value here, not a copy.
- **Coverage gaps, not content, are the main inconsistency.**
  `scaffold_angel_library.py` deliberately rotates the hair, layer and motion
  catalog across angels "so together they exercise the whole library". The
  generic male and Drakn Bound lack whole phases.
- **4_Wardrobe and 5_Scenes hold the character intent** (`aesthetic`,
  `pose`, `background`, `expression`, `holding`), with differences spread
  across most heroes. They fit hero-owned files plus optional base recipes.
- **Scale.** Giving every hero the union of its sex's recipes would change
  source counts as follows (workflows multiply further by engine):

  | Phases | Sources today | Full union per hero |
  | --- | --- | --- |
  | 0_Edit, 2_Studies, 3_Layers | 3,771 | 8,778 |
  | 1_Alpha | 3,390 | 17,886 (800 female outfit recipes x 22) |
  | 4–6 | 3,494 | 15,004 |

  Phases 0, 2 and 3 can be inherited in full at about 2.3 times today's
  count. Alpha outfits and catalog-heavy wardrobe recipes multiply far more;
  direction 7 accepts that growth.

## Direction selected so far (December 9)

These are user selections for the draft. The design is not approved.

1. **Base sets.** Shared recipes live in `data/art/_base_sets/human`,
   `female` and `male`. They use the same phase folders as a hero
   (`0_Edit` ... `6_Finish`) and contain no hero and no slug in file names.
   For example, adding `0_Edit/background/edit-background-custom-basic.json`
   to `human` gives that recipe to every human hero.
2. **Composition.** A `_set` names its shared bases. The female or male
   base is added automatically for each hero from its physique, so a mixed
   set such as Angel Primes works without listing sex per hero.
3. **Expansion at generation.** Each base recipe is expanded in memory for
   every hero in a composing set, with the same `artId`, prompt name and
   workflow name a per-hero copy would have today. Workspaces therefore see
   no rename. Migration is provable when regenerated prompts and workflows
   are byte-identical.
4. **Override.** A hero file at the same relative path replaces the base
   recipe entirely. To inherit and change a little, the hero file uses
   `extends`. Making a personal copy stays a simple file copy.
5. **Generic sets stay sets.** `sovereign-females` and `sovereign-males`
   remain ordinary sets that compose the bases. They may later gain their
   own recipes and lower-level card characters.
6. **Kits and scaffolds wait.** First settle base sets. Then re-analyze what
   `_kits` and the scaffolds are still for, since source-driven generation
   already solved part of the problem they were written for.
7. **Full catalogs by sex.** Phases 0 through 3 (including Alpha outfits)
   are the same for every hero of a sex, and standard wardrobe outfits are
   available to every character. Catalog rotation was a stop-gap. The
   resulting growth in generated sources and workflows is accepted; the
   alternative, generating workflows on demand from a project GUI, is later
   work.
8. **Drift takes the newest style.** Where a rollout was incomplete (the
   ordered Prime and `edit-enhance-pose` for 10 Angel females), the base set
   uses the newest style and those prompts change on migration. Everything
   else must regenerate byte-identically.
9. **Full coverage.** The generic male and Drakn Bound gain 0_Edit and the
   other early phases from the base.

## Prototype (December 9)

The user chose a two-step prototype: a read-only parity check, then a new
`sovereign-test` set. It touches no existing workspace or hero copy.

**Mechanism** (`tools/generators/base_sets.py`, implemented and
fixture-tested in `tools/generators/test_base_sets.py`):

- A set file `data/art/_sets/<group>/<group>.json` composes its set:
  `{"kind": "set", "bases": ["human"], "heroes":
  {"[<division>/]<hero-folder>": "<hero identity path>"}}`. The map is
  explicit because folder and identity names can differ (Drakness uses
  `drakness-thorne.json`). Only the file named after its group folder, with
  `"kind": "set"`, is a set file; source scans, prompt generation and the
  validator skip it as a card. A set without a set file expands nothing.
- Each hero also gets the base for its sex (identity `physique.bust` means
  `female`, `chest` means `male`), after the listed bases. A later base wins
  at the same path, and a real hero file at the target path wins over every
  base.
- A base file `<base>/<dirs>/<words>.json` expands in memory to
  `data/art/_sets/<group>/<hero-dir>/<dirs>/<folder>-<words>.json`. Expansion
  sets `artId` and `heroArt` and replaces `{hero}` with the hero folder.
  Base files must not carry `artId` or `heroArt` themselves.
- The consumers that read virtual cards are:
  - `source_naming.scan`, for names and collision checks.
  - Prompt generation: `gen_prompt.iter_card_paths` and `load_card`.
  - `comfy_workflows.is_text_item`.
  - The validator's `rglob`, `load` and `check_base_sets`.
  - `refresh`, which now accepts a set before its first prompt: groups come
    from sources or set files, and heroes from the source scan.
- A hero file may **replace** a base recipe by existing at its target
  path as a full card, or **extend** it with
  `"extends": "data/art/_base_sets/<base>/<dirs>/<words>.json"` plus only
  the fields that change. Extension expands the recipe for the hero, then
  applies the card's fields. `components` merge in the recipe's order,
  because order shapes the prompt: a replaced slot keeps its place, a new
  slot follows and a `null` slot is removed. `extends` must name a base
  recipe, and the card must belong to a hero listed in a set file.
  Sarazin carries one test of each in `0_Edit/background/` (Basic replaces;
  Custom extends with denoise `~0.85`, `preserve-face-shape` likeness and
  no hair policy). Regeneration changed only those two prompts and the one
  Custom workflow whose denoise changed; the validator, check and prompt
  and workflow tests pass.

  Scaffolds, audits and `check_kits` still see only physical files.

**Parity** (read-only scripts in `tmp\`, phases 0 to 3, 7,161 hero files):
expanding the majority recipe gives the same prompt for 6,178 files (86%):

| Phase | Same prompt | Different prompt |
|---|---|---|
| 0_Edit | 1,339 | 29 |
| 1_Alpha | 2,436 | 954 |
| 2_Studies | 1,835 | 0 |
| 3_Layers | 568 | 0 |

The differences are:

- The generic Female's pinned `runway-lean` figure, in 620 Alpha cards. The
  base uses `{{FIGURE_FRAME}}` from the identity instead.
- The Angel females' older ordered Prime and enhance-pose style (direction 8).
- A per-hero `figureProfile` on Drakn Bound Primes. That is a real hero
  value, so bases need a per-hero override.

Recipe content must keep its original key order, because component order
changes prompt order. Majority content compared with sorted keys is not
enough.

**Placement rules learned:**

- A recipe goes to `human` only when the female and male versions are
  byte-identical. Recipes that differ only in the words female and male
  (for example their templates) stay in separate sex bases.
- Recipes that point at files only some heroes own cannot be shared. That
  covers the sisters' celestial armor, the four Alpha Prime custom-policy
  recipes, female heels and the angel swimwear layers. The validator
  caught all of them. These 30 recipes are left out and wait for per-set
  bases or per-set values.

**Built** (repository data, not committed):

- `_base_sets/human` with 91 recipes, `female` with 928 and `male` with 72.
- Test identities `heroes/sovereign-test/sarazin.json` and `nizaras.json`,
  copied from the generic female and male test beds.
- A `Sovereign Test` workspace entry with status `planned`, plus its home
  and output folder.
- 1,182 prompts under `prompts/sovereign-test/` (3.9 MB).

Compared with the generic Female and Male prompts (names normalized):

- All 42 of Nizaras's prompts that have a generic counterpart are
  identical.
- 209 of Sarazin's are identical; the rest are the generic Female drift
  above.
- 296 recipes have no generic counterpart. They are the catalog items the
  generic heroes never had.

Repository workflows are generated under `workflows/sovereign-test/`:
1,967 files (76 MB), 1,791 for Sarazin and 176 for Nizaras, across Qwen
and FireRed. A rerun of `make` reports all 1,967 unchanged. Nothing is
deployed: the Sovereign Test workspace is registered as `planned` and has
no ComfyUI install yet. The female catalog's 1_Alpha outfits account for
most of Sarazin's count (1,544 Alpha workflows), which previews the scale
concern below.

User test, December 10: Background Custom Basic, the user's Drakness
experiment, became the first recipe added by hand to the female base. It
uses the new `edit-custom-background-wearing-basic.json` policy (extends
`bare-contoured`), so every female composing the base gets it with no
per-hero copy. Drakness keeps her own identical copy until Drakn Sisters
migrate; the user chose to delete it then.

## Bindings today and selected direction (December 10)

| Binding | Today | Selected direction |
|---|---|---|
| Set to workspace | `workflows/workspaces.json` `homes` (`groups`, `workspace`, optional `heroes`; Drakness is a hero-limited second home of Drakn Sisters) | Stays in `homes` |
| Hero membership | Implicit: the folders under `_sets/<group>/` | The set file's `heroes` map |
| Hero to identity | `heroArt` repeated in about 10,900 cards; identity names vary (`drakness-thorne.json`, `female/angelica.json`, `female.json`) | Derived from the set file; cards stop carrying it as sets migrate |
| Divisions | `data/art/_settings/groups.json` (Angel Primes only) | Move into the set file as each set migrates |
| Hero to group (workflows) | `comfy_workflows.hero_homes()` scans generated `prompts/` folders | Read set files (plan task) |
| Kits | `_kits/<slug>.json` and `_kits/angel-primes/<slug>.json` repeat hero, group, slug, class and element; used only by scaffolds and `check_kits` | Rethink their purpose first, then fold what remains into set files (plan placeholder) |

Scaffolds that scan `_sets/<group>` (for example `scaffold_angel_library.py`
and `scaffold_alpha_poses.py`) do not skip set files yet; handle them before
a set with scaffolds migrates.

## Open design questions

- **Retiring per-hero copies.** Proposal, not yet approved for this design:
  once base sets are proven, delete the duplicated per-hero copies and accept
  losing their git history. During the source-naming reset the user accepted
  losing history; confirm that this also covers base-set migration, and
  decide when and how the copies are removed.
- **Set composition file.** Selected December 10: `_sets/<group>/<group>.json`
  (above), so set-specific recipes sit beside the set's definition.
- **Expansion identity.** Prototype answer: above; it agrees with
  `source_naming` and nested outfit folders.
- **Exclusion.** How does a set or hero decline a base recipe? Options are
  an exclude list in the set file or a hero file that disables it.
- **Per-hero values.** Which varying fields are real hero choices (filled
  from the hero or later from kits) and which are drift to normalize?
  Normalizing drift changes prompts, so it needs its own review.
- **Sex-specific templates.** `template` differs in 1,051 files. Decide
  whether female and male bases select different templates or templates
  branch on tokens.
- **Catalog recipes.** Selected: full catalogs by sex (direction 7). Still
  open: how 4_Wardrobe separates standard outfits (every hero) from
  character outfits, and whether 5_Scenes has standard recipes at all.
- **Scale.** Full catalogs take sources from about 10,655 to about 41,668,
  roughly 3.9 times (the analysis table above), with workflows growing
  similarly. A full refresh already takes 8.6 minutes for 16,538
  workflows, so the refresh-speed options in the
  [pipeline plan](../plans/2026-12-03-source-driven-art-pipeline.md)
  (prompt dependency tracking, faster deploy comparison) become
  prerequisites. Decide whether each workspace installs every generated
  workflow or a selection.
- **Low-fit phases.** Do 1_Alpha and 5_Scenes stay hero-owned, or do they
  become base recipes multiplied by per-hero choice lists?
- **Non-human sets.** Elder Dragons need their own base (for example
  `dragon`) or stay hero-owned. Sovereign Dawn and Sovereign Territories
  need a role. Drakn Bound are human males and join the `male` base.
- **Tooling impact.** Identify everything that reads per-hero files today:
  the validator, `source_naming`, `art_layout`, prompt generation, refresh
  scope (`--hero`, `--group`), workflow status, audits, scaffolds and tests.
  Editing a base recipe triggers a refresh for every composing hero.

## Analysis before a plan

1. Classify each varying field per phase as intent or drift, with a repeatable
   read-only script in ignored `tmp\`. First pass done December 9 (above);
   4_Wardrobe and 5_Scenes need a per-field pass before they are designed.
2. Map hero membership, set composition and non-human sets. Membership done
   December 9 (above).
3. Inventory the consumers of per-hero source files and their assumptions.
   Done for the prototype (above); scaffolds, audits and `check_kits` remain.
4. Prototype expansion and prove prompt parity. Done for phases 0 to 3
   (above), with a `sovereign-test` set instead of in-memory only.
5. Return to design review with the results, then draft the plan. The plan's
   later gates decide migration order, file deletion, scaffold retirement and
   the `_kits` redesign. Drafted December 10 as the proposed
   [base sets plan](../plans/2026-12-10-art-base-sets.md).
