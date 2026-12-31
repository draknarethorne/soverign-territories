# Shared base sets for art sources: design draft

**Status:** draft design, updated December 22, 2026 (the
[Phase 1 decisions](#phase-1-decisions-december-14) supersede earlier
text they contradict). The trait-driven unified model (v3e) is still a
prototype in ignored scratch, not the production generator; its code is in
the tracked [prototype folder](../../prototypes/art-workflow-sources/README.md).
By December 19, Sovereign Females, Sovereign Males, Sovereign Test, Drakn
Sisters and Angel Primes had moved to set files (`bases`, `extends` and
`replace`) on the current generator (plan BS0 and BS5a). Drakn Bound and
the non-human sets have not. The
[Phase 1a and Phase 2 plan](../plans/2026-12-22-art-base-sets-phase-1a.md) is the workflow
stream's active plan (since the December 30 close of the
[Phase 1 plan](../plans/_archive/completed/2026-12-10-art-base-sets.md)) and orders the work; this design is not approval to
migrate a set. The [art-data reference](../../data/art/README.md) and
[workflow runbook](../../workflows/README.md) describe current behavior.
The naming/folder-queue V2 foundation and selected V2 templates have since
been promoted and applied to Sovereign Test; runtime prompt composition
remains an open, separate design. The
archived [source-driven art pipeline plan](../plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md)
holds the history this design builds on.

## Governing principle: add once, generate where it belongs

**Selected December 11.** This anchors the entire workflow management
system, not only base sets:

> Add a workflow source once. Generation discovers it and produces
> workflows for every matching character, without editing per-character
> or per-set recipe subscription lists. A source inside a character's own
> directory belongs to that character; it reaches another character only
> when the source or its folder names that character explicitly.

Source-driven generation solved discovery and naming. Base sets must
remove duplicated source definitions without losing that property.
Requiring a new item in every `_hero.json` would fail this principle.

**Current direction:** the [trait-driven design](#trait-driven-selection-december-11)
below supersedes the earlier include-list/profile selection proposals and
the self-review's S2, S3 and selection portion of S5/S6. Those sections
remain historical review evidence, not the current selection contract.
Production generators and schemas have not changed.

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
- Hero identity files do not state sex. `base_sets.sex_of`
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
   *Superseded December 12:* scaffolding retires in Phase 1 (see
   [two phases](#two-phases-december-12)). Every `scaffold_*.py`, every
   `bin\scaffold-*.cmd`, their help and menu entries, the scaffold tests,
   `check_kits` and the 32 `_kits` files are removed before Phase 1 closes;
   `_settings/scene-recipes.json` stays as generator input.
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
  `{"kind": "set", "bases": ["human"]}`. Each hero joins through
  `<group>/[<division>/]<hero-folder>/_hero.json` holding
  `{"identity": "<hero identity path>"}` (December 23; until then a
  `heroes` map in the set file, which is now an error). The link is
  explicit because folder and identity names can differ (Drakness uses
  `drakness-thorne.json`). Only the file named after its group folder, with
  `"kind": "set"`, is a set file; it and `_hero.json` are skipped as cards
  by source scans, prompt generation and the validator. A set without a
  set file expands nothing.
- Each hero also gets the base for its sex (identity `physique.bust` means
  `female`, `chest` means `male`), after the listed bases unless the list
  already names it. `{sex}` in a listed base name is the hero's sex, so a
  set can add its own per-sex layer after the shared one:
  `"bases": ["human", "{sex}", "angel-primes/{sex}"]` reads
  `_base_sets/angel-primes/female/` for an Angel female. A later base wins
  at the same path, and a real hero file at the target path wins over every
  base. Per-set layers hold content that repeats across one set only
  (December 16: the Angels' signature wardrobe and backstage scenes, the
  Sisters' slot cards, rising showcases and backstage scenes).
- A base file `<base>/<dirs>/<words>.json` expands in memory to
  `data/art/_sets/<group>/<hero-dir>/<dirs>/<folder>-<words>.json`. Expansion
  sets `artId` and `heroArt` and replaces `{hero}` with the hero folder,
  `{Hero}` with the folder capitalised (`Azaline's signature gown`) and
  `{HERO_DIR}` with the hero's own piece folder (the identity's folder plus
  the hero folder). A component may list pieces; the hero gets the first
  that exists, and none existing is an error unless the list ends in
  `null`, which leaves the slot out (`"back": ["{HERO_DIR}/wings/{hero}-wings.json", null]`
  gives wings only to a hero who has them). A recipe in a later base may
  `extends` a recipe of an earlier base, holding only what it changes and
  merged as a hero card's `extends` is (below); the Sisters' layer uses
  this to swap in their uniform for three element showcases.
  Base files must not carry `artId` or `heroArt` themselves.
- The female and male bases hold a wardrobe try-on catalogue (December 17):
  one recipe per library garment under `4_Wardrobe/{armor,clothing}/`, so
  every hero can try on the whole library. Theme pieces and heroes' own
  pieces are not catalogued; a hero's own try-on card at the same path
  (Draknoxa's serpent-scale armour) replaces the entry for that hero.
- They also hold a theme catalogue (December 17, user decision; themes
  were previously hero-only files). Each sex has 26 clothing recipes and
  57 scene recipes under `4_Wardrobe/{clothing,armor}/themes/` and
  `5_Scenes/themes/`; Female and Male each have 26 armour recipes. The
  initial male armour catalogue uses the 21 existing matching theme pieces
  plus five user-approved pairings with existing general or related armour.
  When a male recipe uses a shared `data/art/wardrobe/` armour piece, its
  base card lives under `4_Wardrobe/armor/wardrobe/themes/` to match the
  required phase/family layout; theme-library armour remains under
  `4_Wardrobe/armor/themes/`.

  | Theme | Existing armour piece |
  | --- | --- |
  | Celtic | Unisex Scale Hauberk |
  | Danish | Unisex Frost Crystal Armor |
  | Egyptian | Unisex Golden Regalia Armor |
  | Greek | Unisex Hoplite Bronze Armor |
  | Thanksgiving | Autumn's Stagwarden Leaf Armor |

  Each male recipe uses the selected theme's jewellery and footwear. These
  are assembly recipes only; no new armour pieces were created. Female
  Celtic armour pairs the unisex Scale Hauberk with the Celtic jewellery
  and footwear kit; Danish uses unisex Frost Crystal Armor with Danish
  amber-and-silver jewelry and white fur boots; Egyptian uses unisex Golden
  Regalia Armor with the Usekh collar set and papyrus sandals; Greek uses
  the Greek-tagged unisex Hoplite Bronze Armor with Gold Laurel jewelry and
  gladiator-lace sandals; Thanksgiving reuses Autumn's Stagwarden Leaf Armor
  with Thanksgiving jewelry and brown leather ankle boots. The male Greek
  recipe was aligned to the same Hoplite asset. Female armour now covers all
  26 themes. Scene effects use the
  hero's own drift or aura first, then fall back to the shared element
  aura. Hero theme cards remain only as `extends` overlays for real
  differences.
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
  recipe, and the card must belong to a hero with a `_hero.json`.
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
| Hero membership | Implicit: the folders under `_sets/<group>/` | Each hero folder's `_hero.json` (December 23; first the set file's `heroes` map) |
| Hero to identity | `heroArt` repeated in about 10,900 cards; identity names vary (`drakness-thorne.json`, `female/angelica.json`, `female.json`) | Derived from the set file; cards stop carrying it as sets migrate |
| Divisions | `data/art/_settings/groups.json` (Angel Primes only) | Move into the set file as each set migrates |
| Hero to group (workflows) | `comfy_workflows.hero_homes()` scans generated `prompts/` folders | Read set files (plan task) |
| Kits | `_kits/<slug>.json` and `_kits/angel-primes/<slug>.json` repeat hero, group, slug, class and element; used only by scaffolds and `check_kits` | Rethink their purpose first, then fold what remains into set files (plan placeholder) |

Scaffolds that scan `_sets/<group>` (for example `scaffold_angel_library.py`
and `scaffold_alpha_poses.py`) do not skip set files yet; handle them before
a set with scaffolds migrates.

## Proposed unified recipe model (review draft, December 10)

**Status:** proposal for the user's review. It is not implemented, and it
needs approval before any data or schema changes. The prototypes are
read-only scratch: `tmp\base_model\model.py` builds and resolves a factored
tree under `tmp\base_model\out\`, and `tmp\base_model\items.py` adds item
lists under `tmp\base_model\out_items\`.

### Why male and female duplicate today

The prototype put a recipe in `human` only when the female and male copies
were byte-identical. As a result, `human` follows the catalog rotation
rather than the design. Its hairstyles lean female because male Angels
Verael and Vexiel happened to rotate female framing styles.

Of the 55 paired recipes:
- 13 differ only in key order.
- Most of the rest differ only by sex values: `ownBust`/`chest`, string or
  trunks, bikini or brief, and the pose template.
- A few add female-only slots, such as heels or a makeup policy.
- Only 5 are real style splits: ordered Prime ×4 and `enhance-pose`.

Simulating sex values makes 39 of the 55 identical. The 707 female-only
outfits are gendered mainly through their `bust` and `makeup` slots.

### Rules

1. **One recipe, sex sections.** A recipe or folder file has shared fields
   plus optional `female` and `male` sections, and each section overrides
   the shared fields. A section can hold any recipe field, components
   included. A per-hero values file uses the same mechanism.
2. **Eligibility.** The nearest level with any sex section decides. A sex
   without a section is excluded. If no level has a section, the recipe
   applies to both sexes.
3. **Cascading folder defaults.** `_defaults.json` files apply from the
   root down to the recipe's folder, then the recipe itself; a later level
   wins. Components keep their first-declared position and a new slot is
   appended. `null` removes a slot or field after merging, which keeps
   prompt order stable.
4. **Pose catalog.** One global `poses.json` defines named poses, each with
   a suffix plus the fields and components it changes. A recipe or folder
   lists `"poses": ["a", "3qg", "3qr", "crouch"]`, and generation emits each
   pose with its stable name (for example `-3qg`) and `poseSource`. Adding a
   pose to `4_Outfits/_defaults.json` cascades it to every outfit.
5. **Names stay stable,** so generated artIds and workflow paths do not
   change.

Example: the whole robe recipe needs only this:
`{"label": "Ceremonial court robe", "components": {"wearing": "…/ceremonial-court-robe.json"}}`.
The robes `_defaults.json` holds the frame and the poses.

### Measured (phases 0 to 3, prototype bases)

| | Before | After |
|---|---|---|
| Files | 1,091 | 549, including 49 `_defaults.json`, plus `poses.json` |
| Lines | 25,793 | 5,812 |
| Resolved parity | | female 1,019/1,019, male 163/163, slot order included; 0 mismatches |

Recipe sections in the result:
- 389 recipes have no section and apply to both sexes.
- 39 have both sections.
- 62 are female-only and 10 are male-only.

There are 46 pose variants that do not fold yet:
- 41 add a studio frame (background, camera, lighting, sometimes
  photo_style) or change footwear. They sit in Prime, Bare and Footwear,
  where the primary uses a different frame than its studio variants.
- 8 Bare figure variants differ only in component order.
- 1 outfit (silk) has its own `poseSource`.

Proposed fix: the frame belongs to the folder (`_defaults.json`), and a
pose carries only view, label and pose-specific slots. Not yet prototyped.

### Later phases (survey)

- `4_Outfits` in `_sets` holds 2,421 files. 1,844 of them are `-3qg`,
  `-3qr`, `-crouch` or `-a` copies that differ by view; the pose catalog
  removes them.
- `4_Wardrobe` (2,128) and `5_Scenes` (1,308) pick from `motion/*`
  components (`pose`, `expression`) rather than studio views. A single
  catalog therefore needs two kinds of entry: studio views (Alpha) and
  motion poses (wardrobe and scenes). Fixed inline poses stay only for
  unique scene shots; 296 scene files use inline pose text today.
- 4_Wardrobe cards pick per-hero garments (for example, Drakness's
  battle gear), which is the hero data the kits hold today.

### Catalog item lists (prototyped)

`tmp\base_model\items.py` adds item lists on top of the rules above and
resolves every recipe back to today's output with 0 mismatches: female
1,019/1,019 and male 163/163, slot order included.

Rules added:
6. **Item lists.** A folder `_defaults.json` can say
   `"items": "wardrobe/clothing/robes/*"`, with an optional
   `"exclude": [stems]`. Each wardrobe item becomes a recipe with `wearing`
   set to that item. `items` applies only to its own folder; it does not
   cascade.
7. **Item recipe name.** `"itemRecipe": "alpha-outfit-{item}"` is declared
   once in `4_Outfits/_defaults.json` and cascades. Generated recipes keep
   today's path, `{category}/{item}/alpha-outfit-{item}`, so artIds do not
   change.
8. **Refine or stand alone.** A file at a generated recipe's path refines
   it, for example by adding `sheen`. A file at any other path is a
   standalone recipe.
9. **Label default.** Under an item folder, `edit_name` defaults to the
   item's `name`. A pose label overrides it. The default does not apply
   outside item folders, because Bare cards label from their own `name`.
10. **Clean start.** `"inherit": false` ignores folder defaults. Only the
    two source-pose recipes (`source/grounded` and `source/relaxed`) need
    it, because they use a different slot order.

Slot order is declared once in `4_Outfits/_defaults.json`, with `null`
placeholders for the optional slots (`gesture`, `expression`, `footwear`,
`sheen`). Folder defaults are set only when a strict majority of a
folder's recipes agree; a plain most-common rule produced arbitrary labels.

Example: the whole robes folder is one file:
`{"items": "…/wardrobe/clothing/robes/*", "exclude": ["silk-robe"], "components": {"legs_feet": "…/barefoot-flexible.json"}}`.
Dresses and gowns need only their `items` line.

| `_base_sets` 4_Outfits | Today | Rules 1-5 | With item lists |
|---|---|---|---|
| Files | 707 | 187 | 62 (13 `_defaults.json`, 48 recipes, `poses.json`) |
| Lines | 21,081 | 2,457 | 558 |

The whole tree (phases 0 to 3) falls to 425 files and 3,913 lines, from
1,091 files and 25,793 lines today.

The 48 remaining outfit recipe files:

| Kind | Files | Possible removal |
|---|---|---|
| Source-color or own-frame cards (`reference/wardrobe`, celestial, source) | 15 | None; these are unique cards |
| Name aliases: the folder name differs from the item stem (`robe` → `silk-robe`) | 14 | Rename the folder, which changes the artId; 11 are second cards for a garment that already has its own |
| `runway-lean` figure pins | 8 | Converge them to the folder figure (changes the prompt) |
| `sheen` added | 6 | None; small refinements |
| Footwear slot name only (`footwear: null`) | 5 | Unify the `footwear` and `legs_feet` slot names |

Audience: most excludes encode audience rather than choice. In `sets`, 22
of the 24 excluded items are male-tagged. With a sex filter on items, the
excludes reduce to real exceptions, and turning the full catalog on would
add:
- athletic: 7 male, 1 female
- sets: 22 male, 2 female
- costumes: 1 female
- one-piece: 1 male, 1 untagged
- robes: 1 untagged

Wardrobe has 624 items: 177 tagged `female`, 47 `male`, 63 `unisex` and
337 untagged. Untagged garments include all 16 robes, 4 tops, 2 gowns and
2 sets; the rest are capes, jewellery, weapons and similar families. Garment
audience therefore needs a rule (untagged counts as both sexes) or tagging
first.

### Kits fold into hero values (direction selected)

Kit rotation lists retire. Real hero data moves into one hero values file
that later phases read:
- signature armor, weapon, gown and circlet
- heels
- scene and showcase compositions

The roughly 3,500 kit-scaffolded files in phases 4 to 6 then become
catalog recipes plus hero values. Refined in rounds 7 to 9 (below): kit
selection becomes trait filters plus per-hero lists.

### Review decisions (Q&A, December 10)

These are an initial approval; decisions may be refined as the work
proceeds. At each step, check that the result still serves simplification,
de-duplication and reuse, and that the code gets simpler too.

**Goal.** Adding one small JSON file must generate all of its workflows
automatically, as source-driven generation does today, without breaking
that work. A file states only what it changes.

**Rules.** Rules 1 to 10 are approved as the direction.
- **Sex and species are two axes.** Sex sections stay `female` and `male`,
  read from the identity. Species (human, dragon) is chosen by the base set,
  and a non-human base may have its own sex sections.
- **BS1a.** The replace and `extends` mechanism is confirmed as the
  hero-level override.

**Layering, later wins:**
root defaults → phase folder → sub-phase folder → workflow recipe → pose →
hero values.
- Each phase or sub-phase sets a standard frame: background, lighting and
  camera.
- A workflow overrides only what it needs. A scene may override its whole
  frame and still list several poses.
- Shot type (head-shot, chest-up, full body) is an ordinary camera or
  framing component: a folder default, with recipe overrides. No separate
  catalog.

**Poses.**
- There is one catalog. Each entry is a small overlay: a suffix, a label,
  and only pose slots. Those are `view` for studio poses, or `pose` and
  `expression` for motion poses.
- A pose never sets the frame. No current case needs it: the outfit poses
  reach parity with view and label alone. The 41 Prime, Bare and Footwear
  variants that change the frame are drift, and get fixed by giving each
  folder one frame.
- Pose labels append to the recipe label, for example
  `"{{BASE}}, studio crouch"`. This is accepted as a label-only change.

**One inheritance rule.** Piece `extends` (`gen_prompt.load_piece`) and
recipe `extends` (`base_sets.resolve`) become one shared merge. Folder
defaults, sex sections, hero `extends`, poses and pieces all use it:
- Text: `{{BASE}}` or a leading `+` splices in the inherited text.
- Lists: a plain list replaces the inherited one. `"{{BASE}}"` inside a
  list inserts the inherited items. To remove an item, write the full list.
- Components: merge by slot and keep their order; `null` removes a slot.
- `negatives`: ~~always appended~~. Revised December 14: negative lists
  follow the list rule (absent inherits, a plain list replaces, `[]`
  clears, `"{{BASE}}"` splices); see the
  [Phase 1 decisions](#phase-1-decisions-december-14).

**Prompt intent is protected.**
- A migration never rewrites piece text. It is checked by comparing
  resolved prompts; only labels may change.
- Some text that looks like drift exists to drive the model: deluxe poses
  that name the bed or framing, a staircase pose that mentions a skirt,
  heel and toe placement in views.
- Such cases are reviewed one at a time. When a case cannot be
  generalized, it stays a full override rather than an `extends`.
- Drift cleanup comes after the base works, as tracked incremental tasks.

**Outfits and items.**
- **Audience.** Item lists filter by the hero's sex from wardrobe tags
  (`female`, `male`, `unisex`).
- **Untagged items count for both sexes,** but male heroes must not receive
  female-specific garments. The guard has two parts. An outfit folder's sex
  section limits who it applies to (rule 2): gowns and bikinis stay
  female-only. The 24 untagged garments (16 robes, 4 tops, 2 gowns, 2 sets)
  are reviewed and tagged before the full catalog turns on.
- **True duplicates retire.** The 11 second cards that dress the same
  garment as another card retire, and their references are swapped to the
  surviving card. If a duplicate is worth keeping, it becomes a distinct
  garment to expand the catalog.
- **Renames.** The 3 renamed folders (`robe`, `cowgirl`, `yoga`) are
  renamed to match their item. Their artIds change during migration.
- **Figure pins.** The 8 `runway-lean` pins stay as small refinements, so
  their prompts do not change.
- **One footwear slot.**
  - `footwear` and `legs_feet` become one slot, covering feet only.
  - `legs_feet` today holds footwear in practice: about 5,300 uses point at
    footwear pieces.
  - Legwear (leggings, trousers, stockings) belongs to the garment.
  - The one combined piece, `wardrobe/footwear/hosiery/thigh-high-stockings`
    (stockings over heels, 2 uses), is reviewed on its own.

**Remaining sex splits converge.** Of the 55 female and male pairs, only
sex values remain different:
- **A neutral `ownChest` key detail.** It renders the hero's own `bust`
  line for a female hero and her `chest` line for a male hero, taken from
  the identity. `ownBust` and `chest` already exist
  (`gen_prompt.KEY_LABELS`) and stay valid; the male recipes simply never
  used `chest`. With `ownChest`:
  - The 7 Edit recipes whose sections only swap `ownBust` for `chest` need
    no sex section.
  - The 6 custom-edit pairs become one recipe each.
- The male ordered Prime (×4) and `enhance-pose` copies move to the
  `keyDetails` mechanism and the female eye-detail piece. These were drift:
  the male copies were not updated when female moved on.

**File layout (round 6).**
- Keys are written in this order: setup fields (`stage`, `template`,
  `denoise`, `poses`, `items`), `edit_name`, `components`, `keyDetails`,
  then the `female` and `male` sections, which use the same order inside.
- An empty section such as `"female": {}` is the female-only marker: the
  other sex has no section, so it is excluded (rule 2). The prototype has
  87 of these: 76 female and 11 male, mostly 3_Layers garments.

**Other decisions.**
- **Experiment variants retire.** The 32 `-denoise`, `-preserve`,
  `-routing` and `-visibility` tuning variants in 2_Studies retire; the
  tuning is done. Deleting them is part of the migration and is previewed.
- **Generic heroes.** ~~The hero folders in sovereign-females and
  sovereign-males are renamed from `female` and `male` to **Evette** and
  **Kris**, so the folder names no longer clash with sex section keys.~~
  Reversed December 14: the generic `female` and `male` heroes keep their
  names. A hero folder is never a recipe key, so the clash is cosmetic, and
  Workflow V2 replaces the generic name with the loaded person at run time
  (see [Workflow V2 groundwork](#workflow-v2-groundwork-december-14)).
  Renaming now would rename about 1,876 workflows and their output folders
  twice.
- **Elder Dragons wait.** Their base comes after the human base is migrated
  and working.

### Later phases end to end (Q&A rounds 7 to 9, December 10)

Before implementing anything, phases 4 to 7 were surveyed so that the
model covers the whole flow. The survey was read-only (scratch
`tmp\base_model\later.py` and `e2e.py`). A *role* is the same card path
below the hero, with the hero name replaced. A role's base is its most
common hero-normalized content.

| Phase | Cards | Base recipes | Hero card equals base | Hero extends base (average changed fields) | Hero-only |
|---|---|---|---|---|---|
| 4_Wardrobe | 2,128 | 245 | 855 | 1,164 (2.0) | 109 |
| 5_Scenes | 1,308 | 101 | 164 | 1,078 (4.0) | 66 |
| 6_Finish | 68 | 2 | 68 | 0 | 0 |
| 7_Video | 956 | 68 | 386 | 502 (1.4) | 68 |

**Findings.**
- **Automatic application would explode.** Phases 0 to 3 test generation,
  so every hero takes every base card. If later-phase bases applied to
  every hero in the groups that use them, about 4,600 wardrobe, 1,500
  scene and 900 video workflows would be added. Phases 4 to 7 build the
  real cards, so they need a selection.
- **Kits are not a reliable source.** They were curated by hand from
  character data. Later cards were added without updating them, so 1,166
  carded garments appear in no kit, and 170 kit entries are used only in
  other phases. Migration reads the existing cards, not the kits.
- **Differences are mostly rotation picks.** Hero scene changes are
  background 515, pose 489, effects 480 and legs_feet 380, mostly library
  or theme picks made for simplicity at the time. Treating the hero's own
  pieces as hero values removes only 59 of them.
- **Signature content is real.** Her own regalia, wings, jewelry, effects
  and companion, plus the hero-only roles above, belong to the hero.
- **Video.** 951 of 956 videos animate a 5_Scenes card. Within each scene
  family, look 892, camera 859 and audio 855 of 956 match the family's most
  common value. Actions match in only 121, so the motion timeline is the
  per-video content. Reusable timelines already exist in
  `data/animation/sequences` and `motions`.
- **6_Finish** is two base recipes, `polish` and `final`, with no hero
  content.

**Decisions.**
1. **Trait filters generalize sex sections.** A base folder `_defaults` or
   a recipe may declare `"when": {"class": [...], "element": [...]}`. The
   traits are `sex`, `class`, `archetype`, `race`, `element` and rarity
   tier. They are read from the canonical hero card
   (`data/cards/<series>/heroes/hero-*.json`), not copied into art data.
   With no `when`, the recipe applies to every hero of the matching sex.
2. **A hero's later-phase cards** are her own (signature) recipes plus
   every base recipe whose filters match her. Optional `exclude` and
   `include` lists handle the exceptions.
3. **Phased to stay simple.**
   - Migration gives each hero an explicit `include` list derived from her
     existing cards. Every current workflow is kept, with no explosion and
     no filter work.
   - Later, family by family: add `when` filters and drop the per-hero
     lists. Each step is previewed with a dry-run count of added and
     removed workflows before approval.
4. **What is base-worthy.** A role shared by two or more heroes is a
   *starting point*, not the rule. Bases are curated per family by
   character type (class, element, race), so the right characters get an
   expanded base. This must stay within the trait-filter mechanism, not
   become a new system.
5. **Heroes adapt a base.** A hero recipe extends a base scene or wardrobe
   recipe and changes only what makes it hers. For example, Drakness and
   Draknora replace or extend an alchemist scene's background and add
   their own elements. Signature recipes, backgrounds and items exist only
   for that hero.
6. **Rotation picks converge.** Where heroes differ only by library or
   theme picks, the base value wins. This changes renders, so it is applied
   per family with a dry-run diff and approval. Signature recipes,
   hero-only recipes and her own pieces are never touched.
   **Revised December 11:** character picks stay as small curatable
   overlays and converge only when the user curates one; a newly added
   shared item gives every character its defaults until an override
   exists. Picks may be steered by palette and traits. The user is
   "mixed" on variety: it also exercises more art.
7. **Traits come from the hero.** Scenes do not embed traits. A scene may
   still force specific wording when the image needs it (prompt-intent
   protection).
8. **Kits retire.** First, harvest any curation hints they still hold (for
   example, Necromancer means bone armor) into the first `when` filters.
9. **Video split.** Video stays in `data/animation`, because there are
   non-character and other unique animations. Base video recipes per scene
   family carry look, camera, audio and world defaults. A scene-linked
   video file holds only its actions and any overrides. Standalone
   animations stay as they are.

**End-to-end prototype (measured, December 10).** Scratch
`tmp\base_model\later_model.py` factors every phase 4 to 7 card into
`tmp\base_model\out_later\` with three layers: base, then set, then hero.
It expands that tree back independently, and all 4,460 cards match exactly
(none missing, extra or different).
- **Layout.**
  - **Base.** Folder `_defaults.json` plus base recipes, for roles shared
    by two or more sets.
  - **Set.** Set recipes in `_sets/<group>/<phase>/` hold the set's version
    of a role two or more of its heroes use. They extend the base or stand
    alone.
  - **Hero.** A `_hero.json` names her hero card and lists her includes,
    using `folder/*` when she takes a whole folder. Her recipes extend a set
    or base recipe with changes only, or are hero-only.
  - **Derived, not stored.** Ids come from file names, `heroArt` from the
    set file, and the video `source.artCard` from the video name (926 of
    956 videos).
- **Size.** 4,460 files (4.3 MB) become 3,399 files (1.5 MB). By phase:

  | Phase | Cards | Base | Set | Taken unchanged | Extends (average changes) | Hero-only |
  |---|---|---|---|---|---|---|
  | 4_Wardrobe | 2,128 | 142 | 239 | 1,112 | 907 (2.1) | 109 |
  | 5_Scenes | 1,308 | 63 | 123 | 305 | 937 (3.7) | 66 |
  | 6_Finish | 68 | 2 | 0 | 68 | 0 | 0 |
  | 7_Video | 956 | 41 | 60 | 389 | 499 (1.5) | 68 |

- **What the extends files hold.**
  - **Wardrobe.** Mostly library picks. 456 of 907 files hold only picks
    or removals, so they disappear if rotation converges (not selected;
    see decision 6).
  - **Scenes.** Mostly her element flavour: inline `effects` text in 572
    files, plus companion, expressions and her own pieces. Only 134 of 937
    files are picks alone.
  - **Video.** Her motion timeline (`actions`, 412 files) and `world`
    text (239).
- **Trait fit.** Counted per set, for roles two or more heroes share but
  not the whole set. A filter counts only if it names fewer values than
  heroes:

  | Phase | Whole set | One element filter | One race filter | Hero list |
  |---|---|---|---|---|
  | 5_Scenes | 51 | 68 | 3 | 38 |
  | 7_Video | 40 | 41 | 2 | 21 |
  | 4_Wardrobe | 58 | 26 | 15 | 235 |

  Scenes and video already follow element, as `scene-recipes.json`
  intended. Wardrobe selection is mostly hand rotation.
- **Trait source.** Only 20 of 55 heroes have a hero card. Angels carry
  `element`, `alignmentRank` and `archetype` in their art identity
  `profile`, and archetypes are unique per angel (December 11: and a
  proposed `class`). Filters therefore need
  hero card traits, falling back to the identity profile.
- **A `{class}` text token** (names such as "Alchemist's Guild
  Necromancer") saved only 2 files. Not proposed.

### Landscape review (round 10, December 10)

A read-only review of the whole pipeline, upstream and downstream, beyond
the human sets the prototypes measured.

**Coverage today:**

| Group | Characters | Source files | State |
|---|---|---|---|
| Angel Primes | 22 (11 female, 11 male) | about 5,800 | full chains, kit-scaffolded later phases |
| Drakn Sisters | 10 | about 3,700 | full chains |
| Sovereign Females and Males | 1 generic each | about 1,066 | model and outfit test harness |
| Drakn Bound | 10 | 50 (5 each) | Prime, head, default armor, glamour, signature |
| Elder Dragons | 10 | 30 (3 each) | text-to-image Prime, head, lair |
| Sovereign Dawn card art | 174 gameplay cards | 174 stubs | mechanical prompts from the card |
| Epic and Legendary heroes | 15 | none | no art identity; cards lack sex, race and class |

**Found:**

- **No arrival path (original analysis).** A new hero needed an identity plus one of six
  scaffold launchers. The scaffolds held recipe choices in Python (for
  example `PLAN` in the now retired generic scaffolder). The
  model had include lists but no default for a new hero, so scaffolds would
  have survived as include-list writers.
- **Card art is already card-driven.** All 174 stubs have one shape and are
  fully derivable from their card (category folder and `cardId`). Their
  generator, `scaffold_card_art.py`, was retired on December 7, so a new
  gameplay card gets no art.
- **Traits are lookup keys, not only filters.** A dragon lair uses
  `<element>-hoard` and one lair background per element. The same
  per-element flavour sits in the card-art `elements` table, the
  `scene-recipes.json` domain rules and 572 hero scene `effects` lines.
- **Traits live in three places.** Sisters, Bound and dragons have card
  traits. Angels use the identity `profile`. Generic heroes and the 15
  lesser heroes have none.
- **Bound depth.** Bound has 5 files per hero against about 370 per sister;
  full human catalogs would multiply its workflows.
- **Pets.** 22 angel pet identities (`data/art/pets/angel-primes`) are
  referenced by no recipe (companions are copied text), and the 10 pet unit
  cards have no art link.

**Decisions (round 10):**

1. **Set profiles.** A set file names the recipe families a new hero gets
   by default. A new hero is then a card, an identity and one line in the
   set file; `include` and `exclude` record only deviations. Scaffolds
   retire as each set migrates.
2. **Card-driven expansion for card art.** One recipe per card category
   expands over every matching gameplay card, with no per-card stubs (174
   files become about 6). A new gameplay card gets art automatically.
3. **One shared element table.** Per-element values (magic colour, effects
   flavour, lair, hoard, domain background) that recipes read through
   tokens. It serves dragons, card art, scene domains and hero effects, and
   replaces the separate element lists. With it, the Elder Dragons become a
   `dragon` base with no per-dragon recipe files except their own
   pose and effects flavour, held as dragon values.
   First slice (December 16, BS5a item 2): `data/art/elements/<element>.json`
   (schema `_schema/element.schema.json`), one per gameplay element plus
   Neutral. Each `effects` field becomes the hero token
   `{{ELEMENT_<FIELD>}}` (`orbiters` gives `{{ELEMENT_ORBITERS}}`), so a
   new field adds a token without code. The element is the gameplay
   card's, else the identity's `profile.element`, else Neutral; the
   identity's `art.elementEffects` overrides single fields. Every element
   file must define the same fields (validator), and an unresolved token
   fails generation. The shared effects pieces in
   `data/art/wardrobe/effects/elemental/` use these tokens.
4. **Trait source.** Hero card first, then the identity `profile`
   (angels, generic heroes). The validator requires every trait that a
   set's filters and profile use.
5. **The 15 Epic and Legendary heroes** become photo-likeness heroes like
   the sisters and Bound. Each needs an art identity and card traits (sex,
   race, class) before joining a set.
6. **Bound stays light.** Its profile is today's set plus the alpha chain;
   expanding it is a later, approved profile change. (Superseded
   December 11: the Bound take the base under trait rules.)
7. **Pets and companions are in this design.** Companion pieces come from
   the pet and dragon identities (as R8 step 4 did for the sisters'
   dragons), and pet unit cards link to art.
8. The set-level recipe layer and text in folder `_defaults` (notes,
   world) are approved as prototyped.

User guidance: "I think this is a good apprach and helps simplify things,
but we just need to do a second re-review before we move ahead. Always a
double check on what we're doing to make sure we did't over-complication
or oversimplify things as we go."

### BS1e self-review, first pass (December 10)

**Status:** Beacon's own first pass, run at the user's request. These are
proposals for the user, not decisions. An
[independent review](../collab/_archive/completed/2026-12-10-art-base-sets-review/README.md)
by an agent without this conversation's context follows, then the user
decides. Method: walk five cases through the whole model, counting the
files and rules each one needs, and check the decisions against data
(cards, identities, `tmp\base_model\out_later\`).

**Cases walked:**

| Case | What it needs today under the model | Verdict |
|---|---|---|
| Angel (Angelica) | Set line, identity (hand-curated), `_hero.json` with 51 include entries, extends files for her signature and element flavour | Works. Include lists are 35 to 41 entries per Angel or Sister; they shrink only as rotation converges (decision 6). Traits: sex from physique, element from `profile`, no class or race (December 11: Angels now have a class in `profile`). |
| Drakn Bound (Corin) | Set line, identity, the light profile, a per-hero `figureProfile` | Works, but it conflicts with direction 9 (see S3) and has no home for `figureProfile` (S5). |
| Elder Dragon (Pyraxis) | Set line, identity in `data/art/dragons/` (no physique, so no sex), the `dragon` base, the element table, its own pose and effects values | Works once the element table exists. Its "dragon values" have no home (S5). |
| New gameplay unit card | Nothing under the model: card-driven expansion picks it up | Works, but card-driven expansion is a new expansion kind (S4). |
| New Epic hero (Leviathan) | Under round-10 decision 5: a photo-likeness identity and card traits | **Over-simplified** (O1). |

**Simplifications proposed (the model has more rules than it needs):**

- **S1. One way to say who a recipe is for.** Eligibility is expressed
  three ways: an empty `"female": {}` marker (rule 2), `when` filters
  (round 9) and the set profile (round 10). Rule 2 also has a hidden
  hazard: adding a male override to a folder's `_defaults` silently makes
  that folder's recipes apply to males. Proposal: eligibility is only
  `when` (`"when": {"sex": ["female"]}`). Sex sections only override fields
  and never decide eligibility. The 87 empty markers become `when` lines.
- **S2. The set profile is a set-level `include`.** Proposal: use the same
  key at both levels. The set file's `include` lists the default families
  (folder globs). A hero's `include` and `exclude` are deltas to it. The
  migration derives the set's `include` from the folders all of its heroes
  share, so hero lists hold only real differences.
- **S3. One selection rule for every phase.** Phases 0 to 3 give every
  hero the full catalog (directions 7 and 9). Phases 4 to 7 select through
  the profile. Round-10 decision 6 ("Bound stays light") contradicts
  direction 9 ("Drakn Bound gain 0_Edit and other early phases"). Proposal:
  phases 0 to 3 are just families in the profile (`0_Edit/*` and so on).
  Sisters, Angels and the generic sets list them all. Bound lists today's
  set plus the alpha chain, and gaining 0_Edit becomes a later profile
  change. *User decision needed:* does Bound get 0_Edit now or later?
- **S4. Card art reuses item lists.** `items` already expands one recipe
  over a glob of files (wardrobe pieces). Card art expands over a glob of
  cards. Proposal: allow `items` to name card files and filter them with
  `when` on card fields (category, element), so no third expansion kind is
  needed. Poses stay separate because they overlay a recipe rather than
  list files.
- **S5. One home for hero data, and the identity stays hand-curated.**
  Hero values (signature armor, heels, `figureProfile`, dragon pose and
  effects flavour) are said to go in "one hero values file". Identities are
  hand-curated character descriptions, which the build reads but does not
  edit. Proposal: `_hero.json` is that file. It holds the `include` and
  `exclude` deltas plus hero values, and is optional when a hero has
  neither. Its `card` field is dropped: the identity already carries
  `cardId` for Sisters, Bound and dragons. Angels and generic heroes have
  no card, so they fall back to the identity `profile`.
- **S6. Two different `exclude` keys.** Item lists exclude item stems,
  while selection excludes recipe paths. Proposal: keep both, but nest the
  item one (`"items": {"from": "…/robes/*", "exclude": [...]}`) so the
  top-level `exclude` always means selection.
- **S7. Close "sex-specific templates".** `template` is an ordinary field,
  so a sex section can override it (rule 1). The open question can close
  unless the review finds a template that must branch within a sex.

**Over-simplifications found (the model flattens a real difference):**

- **O1. Not all 15 Epic and Legendary heroes are human.** Their cards
  describe Leviathan as an "ancient sea monster" and Granite as "hewn from
  living rock". Stone Sentinel is "carved from living mountain stone", and
  Titan is an "ancient guardian of the mountain peaks", which is ambiguous.
  The others (sage, knight, rider, mage, witch, berserker and so on) read
  as humanoid. Proposal: decision 5 applies only to the humanoid ones. The
  creatures go text-to-image like the dragons, on a small `creature` base
  or as their own recipes. *User decision needed:* the split, and whether a
  `creature` base is worth it for 3 or 4 heroes.
- **O2. "Human" means humanoid.** Hero cards use the races Human, Dark Elf,
  Wood Elf, High Elf, Celestial, Barbarian and Orc (Malakor). All of them
  sit on the `human` base, and their race comes from the identity text.
  That works, but the base name misleads. Proposal: keep `human` and write
  down that it means humanoid. Race is a trait for filters, not a base.
- **O3. Some video sources are not derived.** 30 of 956 videos do not
  follow the `-video-` to `-scene-` rule. Proposal: write "derived unless
  stated", so those 30 keep an explicit `source.artCard`. This is already
  implied; record it as a rule.
- **O4. A missing sex is valid.** Dragons have no physique, so
  `base_sets.sex_of` returns no sex. A `when` that names `sex` therefore
  never matches a dragon, which is correct. The validator must not treat a
  missing sex as an error for non-humanoid sets.

**Checked and kept as designed:** the three layers (base, set, hero), with
the set layer earning its place in 422 files. Also kept:
- cascading `_defaults` and `null` removal
- the pose catalog
- item lists with audience tags
- the one merge rule
- prompt-intent protection
- derived ids and `heroArt`
- the element table
- video staying in `data/animation`
- converging rotation per family with a dry run

**Process gap.** The phase 0 to 3 prototype (`out_items`) and the phase 4
to 7 prototype (`out_later`) use different layouts, and neither applies S1
to S6. Before BS1d, write one short authoring reference that lists every
key, its level and its merge rule. If it does not fit on one page, the
model is still too big. That page is also the easiest thing for the
independent reviewer to check.

## Trait-driven selection (December 11)

**Selected requirements:** workflow-to-character compatibility controls
generation; component compatibility is advisory; character-local sources
remain local. **Proposed mechanics:** the small rule syntax and scratch
classifications below are reviewable, not production schema approval.

### One selection mechanism

1. A shared workflow recipe or ancestor `_defaults.json` may carry `when`.
   Start with `race`, `class`, `sex`, `element` and `bodyType`. The last
   means structural anatomy (humanoid, dragon, creature), not figure text
   such as slim or muscular. Exact vocabulary remains to be approved.
2. Omitted traits impose no restriction. Values within one trait are OR;
   different traits are AND. Parent and child conditions both apply, so a
   child cannot accidentally erase a parent's restriction. No expression
   language, exclusion lists or named profiles are needed initially.
3. Sex sections override prompt fields only; they no longer determine
   eligibility. An empty sex marker in the old prototype becomes an
   explicit `when` condition.
4. Sets still bind character directories to identities and shared bases.
   They do not enumerate recipe families. New matching recipes in an
   already composed base automatically reach its characters. A newly
   introduced base still requires an explicit composition decision.
5. A character-local recipe is selected by its directory, never broadcast.
   It may replace/extend the corresponding shared recipe, or stand alone.
   Its explicit placement is authoritative even when inherited
   compatibility disagrees: report that disagreement rather than silently
   losing the author's local workflow.
6. After selecting a workflow, compose its components and audit their
   compatibility. A race/class/sex mismatch in an armor or clothing piece
   **does not veto** the workflow. A Necromancer scene still generates for
   a matching Necromancer, with an actionable warning naming the component
   and conflicting trait.
7. Malformed JSON, missing referenced files, broken inheritance and invalid
   rule syntax are errors, not compatibility warnings. Missing character
   traits needed for selection are unresolved and reported, never treated
   as a wildcard. An explicitly non-applicable trait is different from an
   unknown one; production validation must distinguish these.

Illustrative syntax (not an implemented schema):

```json
{
  "when": {
    "bodyType": ["humanoid"],
    "class": ["Necromancer"]
  },
  "edit_name": "Necromancer ritual",
  "components": {
    "wearing": "data/art/wardrobe/armor/bone/bone-plate-cuirass.json"
  }
}
```

The cuirass can issue an advisory warning but cannot overrule this
workflow's character selection. Keep the existing `sex` spelling used by
cards; do not introduce a parallel `gender` field.

### Broad by default, specific only when intentional

- Halloween, Christmas, cultural/adventure themes, generic studios,
  wardrobe catalogs and ordinary scenes do not imply a class, race or
  element restriction. An Alchemist's Guild costume scene need not require
  the Alchemist class; an ice-palace location need not require Ice.
- Anatomy and explicit presentation restrictions remain meaningful:
  a humanoid outfit frame is not automatically suitable for a dragon.
  "All races/classes" does not erase the workflow's supported anatomy.
- A deliberately class-specific Necromancer workflow can name that class.
  Logical class/element assignments made during this analysis are scratch
  proposals with provenance, not canonical character or gameplay changes.
- Keep art type catalogs and equipment slots out of the initial selection
  engine. Existing pieces already have `kind` and `tags`; their optional
  compatibility can be audited without building an equipment system.

### Character-owned sources and named sharing

**Selected December 11:** a source's location in a character directory is
its ownership; it needs no `when` or character metadata. A character's
recipes can also serve other named characters, such as a rival Angel or a
special-edition card, without moving them out of that directory into
`_base_sets`. This must hold as more Sister/Angel sets and series such as
a Rival series arrive. **Proposed mechanics** (not schema approval):

- Sharing is declared at any level of the owner's tree, using a key
  such as `character` (name to be approved) with exact identity IDs:
  the revamped `_hero.json` (everything for that character in the set),
  a phase folder `_defaults.json` such as `4_Wardrobe` (all wardrobe), a
  subfolder such as `4_Wardrobe/clothing`, or one workflow. A folder
  declaration covers sources added there later, so a new Drakness
  signature scene reaches her named rival without another edit.
- The nearest declaration wins and replaces, rather than adds to, any
  above it. `character: self` restores owner-only for a branch or one
  workflow, so a broad share can exclude specific items. This differs
  deliberately from `when`, where parent and child conditions both apply.
- Listing a name is explicit placement, like a local source: trait rules
  are not consulted for eligibility; mismatches only warn.
- The recipient supplies identity: likeness, name, traits and sex
  sections. The owner supplies components: `{HERO_DIR}` in an owned source
  resolves to the owner's directory, so a rival using Drakness's
  `{HERO_DIR}/weapons/reaper-scythe.json` mimics her scythe rather than
  failing on a nonexistent file in the rival's directory.
- Precedence for one family: recipient's own local recipe, then named
  sharing, then set, then base. Two owners may share the same family to
  one recipient: `-as-<owner>` names make them two distinct outputs, and
  neither is an error (user decision, December 11). The earlier draft
  treated this case as an error to resolve.
- Sharing names identities only, never trait conditions, and is not
  transitive. A character directory must not become a hidden base: if a
  recipe should reach characters by trait, move it to a set or base.
- A relationship token such as `rival` needs a canonical relationship
  field in identity data; none exists today. Explicit identity IDs work
  until that is approved.
- Workflow names keep the recipient's prefix and record the owner as
  provenance; exact naming is decided with BS1d.

Selected (user answer): declare at every level of the character hierarchy
within the set, not a separate series mirror list. Selected December 14:
the key is `shareWith`, and the set composition file does not declare
sharing.

### Expansion without accidental combinations

The workflow recipe declares expansion: item catalogs and pose lists.
Adding a matching item reaches every workflow family that discovers that
item; it does not multiply every unrelated scene by every garment, weapon
and background. Item metadata supplies advisory diagnostics, not a second
hidden selection engine. An author wanting a restricted generated catalog
declares that restriction on the workflow/folder.

Use the same selection mechanism from 0_Edit through 7_Video. Video still
lives in `data/animation`; a character match does not prove its source scene
exists. Report a missing source as a dependency error. Do not silently drop
the video or invent an input image. Source availability and compatibility
are separate checks.

### Acceptance and migration boundary

The scratch trial must show:

- adding one shared recipe reaches every matching character;
- adding a catalog item reaches its declared families without hero edits;
- adding one character automatically picks up existing matching recipes;
- a character-local recipe appears only for its owner;
- a conflicting sub-item warns while the eligible workflow remains;
- broad themes are not accidentally class/race/element restricted;
- rules with missing traits and broken dependencies are reported;
- added/removed selections and prompt differences are visible.

No exact count or timing for production workflows follows from a source
selection count: poses, engines and dependency availability still matter.
The older parity prototypes preserve today's intent for comparison.
Replacing their historical catalog rotations with trait selection
intentionally changes coverage; preview and approval still precede any
real migration. Independent BS1e review and schema approval remain gates.

### Scratch trial and findings (December 11)

**Review entry:** `tmp\base_model\out_compatibility\README.md`.
`tmp\base_model\traits_model.py` builds the new source tree and selection
manifests. The old `out`, `out_items` and `out_later` trees are unchanged;
intermediate `out_traits*` experiments are superseded, not review targets.
The new output has no `_hero.json` or recipe subscription lists. Set files
retain only identity membership and base composition.

The trial combines the phase 0 to 3 item/pose prototype with later-phase
base/set recipes and owner-local adaptations. Dragon Prime/head sources,
absent from the human prototype, are included locally. Metadata is read
from cards (including dragon unit cards by identity `cardId`), then identity
profiles/physique. Proposed anatomy/race interpretations and classes for
the 15 lesser heroes have explicit provenance in
`_analysis\characters.json`; no canonical identity/card was edited.
The 15 still lack identities and other traits, and are not ready to render.
Angels are not assigned invented combat classes from their names.
(Superseded later on December 11: the user approved Angel classes that
counter each same-element rival; see the
[Angel codex](../codex/heroes/angel_primes_codex.md#classes).)

**Keep it small:** only three existing named wardrobe workflows received
provisional class rules: Necromancer Vestments, Paladin Holy Plate and
Tempest Summoner Vestments. These are review assumptions, not equipment
restrictions or proof that a costume cannot be shared. Existing single-sex
coverage supplied provisional audience conditions, recorded for review;
absence from the old male catalog is not proof of female-only intent.
No class/race/element gate was inferred merely from historical membership.

**Signature boundary:** signature-directory recipes stay local. For other
shared families, use an existing generic library component rather than
broadcasting an owner's signature armor. Where every current variant uses
an owner-specific accent (effects, jewelry, weapon, companion), the generic
candidate omits that accent and local adaptations retain it. These are
explicit composition proposals, not automatic production normalization;
310 field-level proposals are listed in
`_analysis\generic-composition-proposals.json`. A required component with
no generic value keeps the recipe local. This lets a generic Halloween
scene reach everyone without lending Drakness's scythe to every character.

**Measured results:**

| Check | Result |
| --- | --- |
| Add-source/add-character/add-item, local-only placement, advisory conflict, inheritance and video dependency scenarios | 12 acceptance scenarios passed during construction |
| Early resolved fields and component order versus `out_items` | 1,019 female and 163 male, none missing or different (source metadata excluded) |
| Generic Halloween scene | Selected for all 44 current humanoids, regardless of class/race/element; local adaptations still win |
| Source JSON in the new art/animation tree | 3,598, including set files and one synthetic local acceptance source |
| Current characters | 55; 42,272 selected art/animation candidates across phases 0 to 7 |
| Proposed lesser heroes | 15; 4,081 provisional candidates, with missing identity/trait diagnostics |
| Later phases versus 4,460 existing cards | 13,080 candidates: 8,628 additions, 8 removals |
| Advisory component conflicts, current characters | 4,618 selected candidates warn; they are not vetoed |
| Missing upstream scene, current characters | 197 selected video candidates have dependency errors |

These are **selection candidates, not generated ComfyUI workflows**.
Engine multiplication, source-image availability and actual prompt
generation were not run. The eight removals are existing Angel wardrobe
roles affected by the provisional class rules and missing Angel classes;
they are reported, not approved deletions. The existing per-character
signature content stays local. Of the old library-pick-only adaptations,
445 are proposed for rotation convergence in this disposable tree (not
selected: v2 keeps them, see decision 6).

The trial reduces definition duplication but expands workflow coverage.
Broad compatibility cannot also preserve today's arbitrary sparse rotation
without another selection policy. Do not hide a whitelist inside a trait
or invent class restrictions just to hit a smaller count. Output summaries
belong in previews; an intentional new restrictive trait remains a user
decision.

The earlier "Bound stays light" profile decision is consequently an open
coverage conflict (decided December 11: the Bound take the base; see
[independent review decisions](#independent-review-decisions-december-11)), not a feature this trial secretly preserves. The trial
lets Bound receive matching humanoid recipes, with the increase visible.
If limited depth is still required, decide that explicitly before migration;
do not manufacture per-character traits merely to encode old include lists.

**Two implementation gates exposed by the analysis:**

1. **Video follows its source scene's scope.** Some broadly shared videos
   currently point at character-local scenes. The trial reports missing
   source dependencies rather than silently dropping the video. Recommended
   next refinement: scene-linked video expansion follows eligible source
   scenes and can further restrict them, without new character lists.
   Dangling or misspelled references must still error. This rule needs its
   own scratch proof before implementation.
2. **Later prompt order is not proven.** Comparing full resolved fields
   and component order, 1,023 of 4,452 retained later cards are unchanged;
   2,989 differ only in order and 440 have field differences (many also
   differ in order). The earlier later-phase prototype compared dictionary
   equality, which does not establish component-order parity. Its "exact"
   result above must not be read as prompt-byte parity. Restore intentional
   ordering or review each intended change before any migration.

`--check` reproduced all 46,353 selection manifests and their warnings and
errors read-only. Source/old-prototype JSON fingerprints stayed unchanged.
The scripts and generated tree were local ignored scratch at the time; the
December 11 prototype below moved the scripts into the tracked
[prototype folder](../../prototypes/art-workflow-sources/README.md).
No production generator,
schema, workspace, source card or hand-curated identity changed.

### Standardisation prototype v2 (December 11)

**Where:** [prototypes/art-workflow-sources](../../prototypes/art-workflow-sources/README.md)
holds the code, tracked but not tooling. It reads `data/` read-only and
writes only ignored scratch (`tmp\base_model` by default, or
`ART_PROTOTYPE_SCRATCH`). `pipeline_model.py` builds the v2 tree. The other
scripts are the earlier parity prototypes it builds on, plus two
production checks: `naming_check.py` and `drift_inventory.py`. The user
asked to keep the code because the same logic will drive the one-time
`data/art` and `data/animation` upgrade and the generator changes.

**User framing (selected December 11).** Names may change. All ComfyUI
output so far is prototyping, and the library is being rebuilt, so
production names are evidence, not a target. Drifted per-character copies
are inspected and either standardised on a shared definition or retired.
Poorly named or too-general workflows may be renamed or re-foldered where
it makes sense.

**Model additions proven in v2.** These are proposals for BS1d, not schema
approval.

- **Character folders.** A character directory carries `_hero.json` (its
  identity link and any sharing). Set files list bases only. A set file
  may still declare heroes, which is how Sovereign Test's Sarazin and
  Nizaras are found.
- **Named sharing.** A borrowed workflow keeps the recipient's prefix and
  gains an `-as-<owner>` suffix, for example
  `Nyxene_Qwen_Scene_Signature_As_Drakness`. Hyphens never create
  directories. Where siblings share an output folder, the production
  subsection rule gives it a flat sibling folder such as
  `Signature-As-Drakness/`, not `/as/drakness`. Owner slugs must not collide
  with style words. The user preferred this form: "I'm actually a fan of
  -as-drakness".
- **Fallback list.** A component whose value is a list takes the first
  piece that exists for the character. For example, celestial armour uses
  the Sister's own `{HERO_DIR}` piece and otherwise the shared angelic
  piece. If none exists, the output is flagged `missingPiece`. No
  production component is a list today. This answers the user's point
  that a base piece should not need a second `_defaults.json` to reach
  well-known characters.
- **Fill.** A shared item may declare the fields that every character
  supplies (`fill`). A character without them gets a `missingFill`
  warning. The user will re-review this rule.
- **Poses.** `poses: "all"` expands every catalog pose; `posed` holds what
  every re-posed variant changes. `inherit: false` stops folder defaults
  leaking into a standalone card.
- **Video scope.** A video keeps its explicit source scene. If the scene
  exists but is unavailable to that character, the video is skipped with
  an info diagnostic. If the scene exists nowhere, it is an error.
  (Revised December 11: the video follows its scene, including borrowed
  scenes, and non-applicable characters are counted once; see the
  independent review decisions.)
- **Subjects.** A non-character subject has `_subject.json` instead of
  `_hero.json`, with no traits and no base set. The brand is the first
  subject (below).

**Standardisation decisions (user, December 11).**

| Area | Decision | Prototype rule |
| --- | --- | --- |
| Finished experiments | Retire | `ponytail-test` and the 2_Studies tuning variants retire; Angelica's celestial experiment template retires |
| Celestial armour | One shared workflow per item, keeping each character's own pieces | The prototype used Alpha; the later production decision below places the family in Wardrobe |
| Heels | Name after the art | Bare-fed `3_Footwear/heels/signature` (her signature heels, else stiletto pumps) and Prime-fed `heels/simple` |
| Barefoot | Same as heels | `barefoot/prime` becomes `barefoot/simple` |
| Sister wardrobe pieces | Link to the element trait | 41 single-Sister pieces move to the human base with `when: {element, sex: female}`, which reaches each element-twin Angel |
| Class-flavoured pieces | Gate by class | 9 pieces get `when: {class, sex: female}`; Drakness's necromancer harness skips her twin Nyxene |
| Pieces every Sister has | Stay local | 5 per-Sister slots (battle gear, celestial armour, dawn regalia, casting gown, signature robe) |
| Angel class armour | Settle; the class owns the piece | The paladin-plate and necromancer-vestment Angel cards (October wardrobe tests) retire. Paladin plate moves to the human base with `when: {class: [Paladin]}`; necromancer vestments were already class-gated. Angels now have classes (each counters the same-element rival's class), so Seraphine, a Paladin, gets paladin plate by class and the other 9 cards settle |
| Character wardrobe choices | Keep them | Overlays that only pick or remove library pieces stay as small curatable character files; a new shared item gives defaults until the user curates an override |
| Brand | Its own subject | `_subject.json` with no traits or base; its 18 workflows (16 art, two video) are its own |
| Test material | Sovereign Test is the permanent test workspace | The custom-policy Primes and the `video-prime-custom` move from the generic female to Sarazin; the generic heroes stay real generic heroes (AT12), named `female` and `male` (December 14; the Evette and Kris rename is reversed) |
| Pastel test layers | Generalised | Angelica's and Angelo's test-bed underlayers became catalog `studio-pastel-*` pieces |
| Output subsections (finding D) | Keep the production rule for now | A new sibling moves an existing workflow's renders into a subsection; re-decide after real renders (AT13) |

**Production celestial placement (December 18).** The female base owns
four `4_Wardrobe/armor/wardrobe/celestial` recipes (plate, fitted plate,
skin armour and skin suit) and four `4_Wardrobe/showcase/celestial` recipes (plate and skin,
Rising and Ascended). Each recipe tries the character's own armour first,
then the shared angelic piece. A wearer can start a showcase with an A-pose
or the matching Wardrobe result. The generic Female, Angelica and Sandalyn
inherit the same plate Rising recipe; set and hero overlays keep real
weapon, effect and headwear differences. The Alpha pose tests for the four
armour variants are retired. Covered source-colour edits remain separate
Alpha reference edits, not celestial armour workflows.

**Measured (post-merge clean run, December 11).** The full chain ran in a
fresh scratch folder in 6.8 minutes, and every step exited 0. An earlier
clean run before the merge produced the same results. A later rebuild
(about 6.1 minutes, every step exiting 0) after the Angel classes and
kept character choices changed the rows marked "updated".

| Check | Result |
| --- | --- |
| Acceptance and standardisation proofs | 21 pass (sharing, video scope, celestial, gating, heels, Sovereign Test, class armour, brand, barefoot, retirements, fill); the class-armour proof now requires every Paladin, Seraphine included, to get holy plate |
| Early-phase parity with the earlier prototype | Female 1,019 and male 163, none missing or different; 31 female retired |
| Retained later cards rendered through the production prompt generator (updated) | 4,450 identical, 0 content differs, 9 class-settled, 1 moved to test; none silently lost |
| Celestial prompts | 81 identical; 4 differ only because Angelica's experiment template retires |
| Production naming, 57 characters (updated) | 12,839 production outputs and 49,140 v2 outputs. 12,653 names unchanged; 109 render prefixes and 13 install folders change. No naming errors |
| Production outputs removed (updated) | 186, each with a reason: 108 renamed, 62 retired, 9 class-settled, 5 moved to test, 2 generalised |
| Source tree (updated) | 4,087 source JSON files, including 1,509 in 4_Wardrobe with the kept character overlays; 72 characters and subjects (15 are proposal-only lesser heroes); 53,525 selections; 5,417 advisory warnings; 0 errors |
| Read-only `--check` | Reproduced all selections; inputs unchanged |

The first run's 436 content differences all came from one prototype rule
that deleted 445 character overlays holding only library picks (for
example, Angelica's own gown, jewelry and makeup on a showcase card). The
user chose to keep those choices (decision 6, revised), so the rebuild keeps
the overlays and every retained prompt matches production. Angel classes
are read from each identity's `profile.class`. The added outputs come from
broad trait selection, mostly base catalog items (33,115), and are coverage
to review, not approved workflows. Selection counts are not generated or
render-ready ComfyUI workflows.

**Debt.** `pipeline_model.py` is about 79 KB and mixes discovery,
resolution, standardisation and analysis. It also depends on the v1
helpers' scratch output. Split it into cohesive, tested modules, and keep
one-time migration logic separate from generator behaviour, before any of
it becomes tooling (BS1d).

### Independent review decisions (December 11)

Two independent reviewers (Harbor and agent-839b52336d09) rebuilt v2,
reproduced its totals and simulated a new set; their findings and
questions are in the
[review brief](../collab/_archive/completed/2026-12-10-art-base-sets-review/messages/20261211T044420Z-agent-988b0aa1a698-review-brief.md).
The user then decided the following; they supersede the earlier text they
contradict. The v3 prototype now exercises these decisions in scratch; the
remaining Phase 1 work and production implementation/migration stay open under
BS1e and BS1d.

| Area | Decision |
| --- | --- |
| Missing traits | A character missing a gating trait gets one warning listing the families it skipped; `--check` fails for cast sets. A `when` value outside the known vocabulary is an error |
| Outfit audience | No folder-wide sex gates on `4_Outfits`; only truly sex-specific items carry `sex`; untagged items reach both sexes |
| Drakn Bound | They take the base under trait rules, superseding round-10 decision 6. Base wardrobe defaults are split by sex first, so female jewelry and bare feet never reach men; volume is a per-workspace selection concern |
| Pose `when` | An explicit `when` on a pose selects; a pose without one reaches everyone and warns on a misfit |
| Element-gated Sister pieces | Reviewed one by one: generic element garments become element-gated library items; truly personal pieces stay local and reach the Angel twin by named sharing. December 12: the review comes after v3, as the work moves along. The rule is variety first. A piece is gated only when it is truly element-, character- or set-specific and unique; otherwise it reaches everyone it suits, so restrictions do not starve characters of choices. v3 keeps v2's gating and reports per-element variety (how many pieces each element and each character receives) as evidence for the review |
| `fill` | Keeps the shared default and flags the character "should curate"; never strips the default |
| Video scope | A video goes wherever its scene goes, including borrowed `-as-` scenes; characters without it are counted once as not applicable; a scene that exists nowhere is an error |
| Two owners, one recipient | Gives two `-as-` outputs; no longer an error |
| Proposal-only heroes | 0 selections until they have an identity |
| Identity keys | Tooling keys on the identity; the validator enforces globally unique slugs, since names are built from them |
| Sovereign Test tuning variants | The 27 retire |
| Angel set defaults (December 12) | `angel-primes` declares its wings (`back`) and elemental drift (`effects`) once as templated set defaults (`{HERO_DIR}/wings/{hero}-wings.json`, `{HERO_DIR}/effects/{hero}-elemental-drift.json`). Each Angel still resolves her own files, and a scene can still override them. In v2, 255 Angel scene files repeat these templates: 26 would disappear and 76 would keep only a pose pick |
| Missing own piece (December 12, Harbor Q-503232aea58b-6) | An absent character file is allowed: the recipe uses its shared fallback, and the preview reports it once per character ("uses the shared X"). A typo is caught from the other side: a file in a character folder that no recipe, fallback or template references is an orphan-piece warning. The Angel wings and drift defaults get element-keyed shared fallbacks, so a new Angel needs no files; goal #1 proof 2 runs against `angel-primes` as well as a generic set. Supersedes "a misspelt character piece or fallback entry is an error" (a fallback entry naming a shared piece that does not exist is still an error) |
| Required traits (December 12, Harbor Q-503232aea58b-7) | Each base declares the traits its characters must carry (`human`: sex, plus race once filled), and a set may add more (`angel-primes` and `drakn-sisters`: element and class). Only a required trait that is missing warns (and fails `--check` for cast sets); a trait that is neither required nor present is not applicable and stays quiet, so sexless dragons and the brand subject never warn. Sovereign Test's Sarazin and Nizaras get an element and a class so the test set exercises those gates |
| Honest fallback names (December 12) | When a fallback gives most characters something generic, the outputs say so: the shared version gets its own honest name (for example `heels/stiletto-pumps`), and only characters with their own piece get the personal name (`heels/signature` for the 10 Drakn Sisters). One recipe whose output name hides a generic fallback is not allowed |
| v3 housekeeping (December 12, Harbor notes) | Output subsections (AT13) are decided before any set migrates, so renders are not re-filed afterwards; previews group warnings by cause; the prototype chain includes `traits_model.py` |
| v3a follow-ups (December 12, user) | Men get `combat-boots` where a female default (bare feet, anklets) no longer applies; 247 prompts change for this reason. The 73 untagged female-looking outfit items are tagged `female` in v3b (a data change previewed, and checked with `bin\check.cmd` at migration). Sovereign Test traits: Sarazin Fire/Paladin, Nizaras Water/Necromancer. The Angel wing (`white-angel-wings`) and drift-by-element fallbacks stand as proposals. The `sovereign-*` sets are workspaces, not cast sets, so a missing trait there does not fail `--check`. The Drakn Bound piece folders are renamed to their slugs through the rename map; a reused folder name stays a warning. The 3 base videos (domain, elegant-casting, battle) retire, because every owner of those scenes has its own video |
| v3b follow-ups (December 12, user) | A new Angel without signature pieces gets the blessing, domain and garden table scenes through shared fallbacks; existing Angels' prompts stay identical. The 24 untagged items (15 robes, 5 unisex garments, 4 keep-current-outfit) stay sex-neutral. Celebration, realm and haunt become table recipes in Phase 1 by the G16 mechanism. The Angel wings default extends to showcase, glamour and themes in Phase 1 only where prompts stay identical. Female-looking pieces reaching men (1,844 warnings, 308 heels selections) wait for a Phase 2 tagging pass, and the warnings stay visible. `scenePicks` in `_hero.json` is approved as the single home for a character's own scene picks, with no second copy in identities or scene files; Phase 2 looks must absorb these picks, not duplicate them |
| BS1g homes (December 23, user) | Supersedes the `_hero.json` home above: a character's scene picks live in `_scene_picks.json` beside her table scenes (`<hero>/5_Scenes/character/`), where a reader looks for scenes. Element materials are a standalone, reusable `_settings/materials.json`. A character whose lookup key no table row covers fails validation and blocks prompt generation instead of warning. The `tableRecipe` key is approved; extending the table concept to other areas, and how table scenes relate to concrete base-set scenes, are open for discussion |
| `_hero.json` started (December 23, user) | Set membership moves from the set files' `heroes` maps into each hero folder's `_hero.json` (`identity`, schema `set-hero.schema.json`), the v3 shape. `castCategory` (`Sisters` or `Angels`) marks the likeness cast, replacing the `_kits` cast lists; the folder name is the slug. Prompts and workflows were unchanged. `shareWith` stays v3 work |
| Kits and scaffolds retired (December 23, user) | G15 is met: the 32 `_kits`, every `scaffold_*.py` with `template_paths.py`, the `bin\scaffold-*.cmd` launchers and `check_kits` are deleted. The only kit-unique values were stale copies of the shared elemental showcase effects, so nothing moved. A new character's cards come from its `_hero.json` and the base sets; a new shared card or pose variant is added to a base set |

### v3c prototype result (December 12)

The scratch-only v3c run uses an existing set-specific scene as the
celebration row baseline, falling back to the human-base scene where the set
has none. Character-specific deviations are stored once in `_hero.json`
`scenePicks`; group table rows keep the shared set behavior while making the
scene available through trait lookup. All 92 converted output IDs and card
payloads matched, with no additional outputs or restored files. The identity-
only Angel proof passed for the blessing, domain and garden scenes; no pick
overlaps an identity `default*` field or a scene-table value. Only the
`showcase` wing default passed the unchanged-card gate; `glamour` and `themes`
did not, so they remain outside Phase 1. This is prototype evidence only:
production data, schemas, generator, workspaces, renders and migrations were
not changed.

A v3d read-only audit page (December 13) explains the same conversion for
human review. It covers each output delta by cause, every production source
file's fate, and the parent file that now supplies each removed value. See
the [prototype README](../../prototypes/art-workflow-sources/README.md#v3d-audit).

**Goal #1 acceptance (December 12).** The add-once principle is accepted
only if these zero-character-file cases work:

1. A new base item reaches both sexes.
2. A new character added with only its identity (carrying its traits) and
   one `_hero.json` that links that identity into a set gets the full
   catalogue, with no art, overlay or workflow files.
3. A new pose reaches every matching workflow.
4. A character's local file overrides the shared one.
5. A share reaches only the recipient it names.

Each case counts the files it touched. Kept per-character picks are the
user's curation choice; they are not required for a character to work.

**New-character arrival, by stage.** Only the first stage belongs to the
art model; the later ones are pipeline prerequisites, and none of them is
art scaffolding.

| Stage | Needs | Not needed |
| --- | --- | --- |
| Get workflows | The identity, with its traits (or a card that carries them), and one `_hero.json` linking it into a set | Any art, overlay or workflow file in the character folder |
| Render | Reference photos | More source files |
| Deploy | Today, group and workspace entries; BS1d should derive these from the set where it can | More source files |
| Make it the character's own | A local file per unique, extended or adapted piece, added only when wanted | — |

### Generator changes required before migration (December 12)

The prototype proves the model in scratch; the production generator still
works the old way. The user asked that these code changes be specified
before any implementation, because the new `data/art` attributes mean
nothing until the generator and validator enforce them. The order follows
the game-data rule: approved rule, schema, validator, generator, tests,
and only then migration. Nothing here is approved for implementation yet
(BS1d), and every schema change needs the user's approval when it is made.

Production code today (read-only survey, December 12):

| Module | Role today |
| --- | --- |
| `tools/generators/base_sets.py` (179 lines) | Expands `_base_sets/<base>/` into per-hero cards in memory; picks bases by sex (`sex_of`, `bases_for`); `resolve` merges `extends` |
| `tools/generators/gen_prompt.py` (1,238 lines) | Loads cards and pieces (`_load_chain`, `load_piece`, `load_identity`), resolves tokens and components, writes prompts, prunes orphans |
| `tools/generators/gen_animation.py` (273 lines) | Builds video prompts from art cards via `art_source_paths` |
| `tools/generators/source_naming.py`, `art_layout.py` | Output names, render prefixes, subsections and stage/family folders |
| `tools/workflows/comfy_workflows.py` (2,587 lines) | Builds and places workflows; `hero_homes` scans hero folders; workspace homes come from configuration |
| `tools/workflows/custom_workflows.py`, `refresh.py` | Deploy and refresh scopes |
| `tools/validators/validate_data.py` | Schema and data checks, including `check_base_sets` |
| `tools/generators/scaffold_*.py` (9 scripts) | Copy per-hero files; this is the scaffolding goal #1 removes |
| `data/art/_schema/*.json` | `art-card`, `art-piece`, `hero-identity`, `field-vocabulary` and others |

Changes, grouped by the attribute or behaviour they enforce:

| # | Attribute or behaviour | Schema and validator | Generator | Proof |
| --- | --- | --- | --- | --- |
| G1 | `when` trait selection (race, class, sex, element, bodyType) on workflows, folder `_defaults.json`, items and poses | `when` key in the card, piece and defaults schemas; values checked against `field-vocabulary.json`; an unknown value is an error | Replace sex-only base selection in `base_sets.py` with one trait resolver (card first, then identity `profile`); binding pose `when` | Fixture per trait; the "Paladn" typo fails |
| G2 | Required traits per base and set | `requiredTraits` in the base and set files | Missing required trait: one warning per character listing skipped families; `--check` fails for cast sets; otherwise not applicable and quiet | Dragon, brand and generic heroes stay quiet |
| G3 | Cascading `_defaults.json` and sex sections | Defaults schema (poses, wardrobe defaults, `female`/`male` sections) | One shared merge for pieces and recipes, nearest wins, in place of separate chains in `base_sets.resolve` and `gen_prompt._load_chain` | Parity: factored tree prompts match today's |
| G4 | Pose catalogue and `poses: "all"` | Pose catalogue schema; pose names validated | Expand one recipe into its pose variants at generation; variant names through `source_naming` | Goal #1 proof 3: a new pose reaches every matching workflow with 0 character files |
| G5 | Character-local standalone, replace and extends | Existing keys; an orphan local piece is a warning | Owner-only resolution; absent own file uses the shared fallback with one info line per character | Goal #1 proof 4 |
| G6 | Named sharing and `-as-<owner>` | `shareWith` with exact identity IDs at `_hero.json`, phase, subfolder and workflow levels of the owner's tree only (not the set file); nearest declaration wins, `self` narrows, never transitive | Recipient resolution with `{HERO_DIR}` bound to the owner; `-as-<owner>` names and save prefixes; two owners give two outputs | Goal #1 proof 5 |
| G7 | Set defaults with templates (Angel wings and drift) | Set-file defaults; element-keyed shared fallbacks | Template substitution per character, with fallback | Proof 2 on `angel-primes` |
| G8 | Honest fallback names | — | Shared fallback output gets its own name; the personal name only when the character has its own piece | `heels` split |
| G9 | Videos follow their scene, including borrowed scenes | — | `gen_animation.py` takes its scope from resolved scene selections, not from file presence | Borrowed scene gets its video |
| G10 | `fill` flags "should curate" | — | Keep the default; info diagnostic | Fixture |
| G11 | Identity keys and global slug uniqueness | Validator rejects duplicate slugs across sets | Tooling keys on identity; set-name consumers (`identity_audit.py`, `codex_drift.py`, `people_gallery.py`, `likeness_library/rendering.py`, `dragon_companions.py`) move off folder names | Second `nyxene` is rejected |
| G12 | Diagnostics | Error, warning and info specification | Preview and `--check` group by cause | Warning totals per cause |
| G13 | Output layout and deploy | — | AT13 subsection rule fixed first; a reviewed rename map lets deploy relocate removed, renamed and moved outputs in workspaces | Dry-run deploy lists every move |
| G14 | Scale | — | Each workspace gets the full eligible static catalogue, with no per-workspace allowlist or cap (December 14, superseding "per-workspace selection before migration"); `hero_homes` and workspace entries derived from set files (BS3a) | Output counts per workspace recorded; refresh time and storage recorded when measured |
| G15 | Retire scaffolding | — | All scaffolding retires before Phase 1 closes (December 12), not set by set: the 9 `scaffold_*.py` scripts, the 6 `bin\scaffold-*.cmd` launchers and their help and menu entries, the scaffold tests (replaced by the goal #1 proofs), `check_kits` and the 32 `_kits` files, after a check that every kit value is in the identity or the converted tree or is listed as stale | No `scaffold` reference left in `tools`, `bin` or `.github`; new characters in `angel-primes`, `drakn-sisters` and a generic set get their full chain, scenes and videos from identity and set membership alone |
| G16 | Table-driven character scenes | Scene recipes declare their lookup keys | Base or set scene recipes (domain, duty, quiet, craft; `celebration`, `realm` and `haunt` checked too) look up their rule-driven fields in `_settings/scene-recipes.json` at generation. Keys: `element` (domain), `class` (craft), identity `profile.alignmentRank` (duty, quiet). Rank is a lookup key, not a G1 selection trait. A missing key warns like a missing required trait. Phase 1 keeps today's reach by placing each recipe in the sets that have it today (`angel-primes`: domain, duty, quiet; `drakn-sisters`: domain, craft). Implemented December 23 in `tools/generators/scene_tables.py` (keys in the [authoring reference](art-base-sets-authoring.md#recipe-and-defaults-keys); homes per the BS1g decision). An uncovered key is an error, not a warning | The 85 scaffold-made scene files regenerate byte-identically and are then deleted; the one Angel without a quiet scene is reported for a decision. Measured: 86 files, all reproduced; every Angel has a quiet scene |
| G17 | Provenance and identity fallback | — | Each output's info log names where each slot came from (recipe, folder `_defaults.json`, set, identity `default*`, base set or scene table). The six identity `default*` fields keep exactly today's behaviour and the whole precedence chain in `gen_prompt.py` (stage and sex default, `realmByGroup`, identity field, `aPoseFootwear` switch, recipe wins) | Identity-fallback proof: the same slots resolve to the same values as the current generator |

Code organisation: the prototype's `pipeline_model.py` is not production
code and is not copied in. The trait resolver, merge and naming land as
small modules beside `base_sets.py`; `gen_prompt.py` and
`comfy_workflows.py` are already large, so new responsibilities go into
extracted modules rather than into them.

The one-page [authoring reference](art-base-sets-authoring.md) (BS1e) is
the contract these changes
implement; the reviewed migration-decision file is input to the one-time
upgrade only and is never read by the generator.

### Two phases (December 12)

The user split the work after Harbor's scoping review (the
[review brief](../collab/_archive/completed/2026-12-10-art-base-sets-review/messages/20261211T044420Z-agent-988b0aa1a698-review-brief.md),
Q-503232aea58b-9 to -11). `_base_sets` exist to remove the duplication
and drift in today's `data/art`. A new `.json` dropped into a base set
must reach the right characters, classes and elements automatically, and
set-specific workflows must stay possible. The prototype is a one-time
converter: judge the converted JSON and future authoring, not the
converter code. Revamping JSON formats and simplifying tags are not part
of the conversion.

**Phase 1 changes the mechanism, not the content.**

- Convert to `_base_sets`, get generation, deploy and publish working,
  and fix bugs. Prompts must match the settled outputs: the
  byte-identical prompts plus the reasoned removals, renames and decided
  additions. Any difference is either already settled or a Phase 1 bug.
  The user clarified on December 12 that expected changes are not
  pre-listed one by one. Not every prompt needs to match, but every
  difference must be accurate and understood. The parity report
  therefore sorts each changed, added, removed or moved output by cause,
  such as a rename, a share, new reach through a trait, or a retirement.
  It gives counts and samples for each cause. Any output whose change
  has no known cause is a bug to fix before Phase 1 closes.
- **Character pieces stay in `data/art/heroes`** (user, December 12).
  The identity file and the character's own pieces under
  `data/art/heroes/<group>/…/<hero>/` are reusable pieces, not
  workflows. `_sets` holds set-specific workflows and pieces only.
  Conversion does not move hero pieces into `_sets`, and retiring the
  scaffolds does not delete the pieces they wrote; they are data.
  Renames apply to identity and hero-piece references too.
- Retire all scaffolding (G15). This includes making character scenes
  table-driven (G16), so nothing depends on a retired scaffolder.
- Keep the identity `default*` fallback exactly as today, and add the
  provenance line (G17).
- **Absorbing repeated character files (Q-503232aea58b-9).** The about
  545 character files that only repeat a value identical across a set,
  or across same-element characters, may be absorbed during conversion,
  bounded so it cannot widen the scope:
  - It is a separate, last converter step, run only after parity passes
    without it.
  - It absorbs only exactly identical values, into the two layers Phase 1
    already has: set defaults, and element-keyed set defaults.
  - Every absorbed file is listed in the preview, and prompts stay
    byte-identical.
  - Any cluster that needs a new mechanism, a judgment about the owning
    layer, or a prompt change goes to the Phase 2 list instead.
  - If the step threatens the Phase 1 schedule, it stops and the
    remainder moves to Phase 2.
- Folder `_defaults.json` written from repeated slot picks is Phase 2.
- Anything that improves content goes on the Phase 2 candidate list, not
  into Phase 1, even when it is easy. Phase 1 ends with a read-only
  candidate report covering:
  - repeated slot picks;
  - unabsorbed repetition;
  - names and tags used inconsistently;
  - `{HERO_DIR}` items that form a look;
  - defaults wrong for their context, such as heels with armour;
  - custom policy pieces no converted recipe references.

**Phase 2 changes the content, deliberately.** Each step is previewed by
prompt diff and by the list of affected outputs, and the user approves
content changes per family. In order:

1. Decide which layer owns which default: base set, set, folder
   `_defaults.json`, character or recipe. Also decide where the scene
   table lives, and whether looks extend the identity (`art.looks`) or
   sit in a sibling file.
2. Make names and tags consistent, including the key merges M1 to M5
   (Q-503232aea58b-8).
3. Add named character looks: `default`, `robe`, `battle`, `lineup` and
   `signature`, with a signature pose.
   - The existing `art.default*` identity fields fold into the `default`
     look.
   - An inherited look acts as one unit, so armour boots never mix with
     signature heels.
4. Tooling proposes looks; the user approves them before any recipe uses
   them. Character JSON stays hand-maintained.
5. Push the remaining repetition up, add signature looks and poses, then
   remove the old aliases.

## Workflow V2 groundwork (December 14)

A side-bar Beacon prototype,
[comfy-filename-naming](../../tools/workflows/sovereign_territories_nodes/README.md),
showed that ComfyUI custom nodes can supply at run time what the
generator writes into every workflow today. A loader node passes on the
input image's filename, and a naming node builds the save path from it,
so one workflow files each output under the loaded person and source ID.
Its [design notes](../../tools/workflows/sovereign_territories_nodes/DESIGN-NOTES.md)
also propose dropdown nodes that pick a pose, garment, background or size
when a job is queued, instead of the generator writing one file per
choice. Early trials with hand-converted Sovereign Females workflows were
useful, and the user intends to pursue it after the base-set work.

**Direction (user, December 14).** The generator will read the same art
JSON to produce two kinds of workflow:

- **Static workflows**, as today and as Phase 1 delivers them: every
  choice expanded into its own file.
- **Workflow V2** (working name): runtime-choice workflows whose dropdowns
  cover the common choices, such as poses. Choosing a pose still files the
  output in its own subdirectory and changes the output filename, as the
  pose subsections do today. V2 will not pre-generate pose variants.

V2 is designed after the base-set work (plan BS8). Phase 1 does not build
it, but what Phase 1 delivers must support it or adapt to it easily.

**Decisions (December 14).**

- The generic heroes keep `female` and `male` (above). V2 replaces the
  generic name with the loaded person (`{name}`).
- The output subsection rule (AT13) stays as today: siblings in one
  output folder each get a subdirectory and a name token, and the base
  keeps the folder. The rule depends only on the set of names sharing the
  folder, and that set comes from declared data (groundwork 1). A V2
  choice is therefore placed against the same declared set the static
  generator expands, so a chosen pose lands in the same subdirectory with
  the same filename as its static twin. V2 does not skip or reimplement
  the rule.
- V2's name, templates, nodes and workspace opt-in are V2 design work.

**Phase 1 groundwork.** These are constraints on how Phase 1 is built, not
features. Each is checked as a BS1d entry item.

1. **Choices stay declared data.** Poses (the catalogue and `poses`
   lists), item lists, engines and frames stay declared in data, with one
   stable name token and label per choice. Phase 1 never adds a source
   file per choice. A V2 export can then list the choices from the same
   data.
2. **One assembler for prompt and output path.** A single
   side-effect-free function takes a recipe, a character and the chosen
   values, and returns the ordered prompt sections, the provenance (G17)
   and the full output path: the output directory, including any
   choice subdirectory, and the output filename. Static generation loops
   over the choices and writes files; a V2 export or dropdown node calls
   the same function with one chosen combination. Prompt order,
   deliberate repeated anchors and output placement therefore come from
   one place (the prototype's "one prompt assembler" rule).
3. **Output paths are a function of declared choices.** `source_naming`
   derives the name and prefix from the recipe path plus the choice
   tokens, and the sibling subsection rule (`add_output_subsections`)
   places each choice from the declared sibling set for its folder, not
   from whichever files a run happened to write. The assembler applies
   that rule, so choosing a pose at run time yields the same subdirectory
   and filename token as the static workflow for that pose. Today the
   rule runs as a batch pass over generated variants; Phase 1 keeps its
   results unchanged while making it callable for one choice against the
   declared set.
4. **Slots stay identifiable.** Component slots keep stable names and
   positions after merging (G3), so a runtime choice can swap one section,
   such as the pose, without re-deriving the prompt.
5. **Templates are chosen in one place.** Template selection stays a
   single mapping, so a V2 twin template can be added per set later as an
   opt-in.

**Input and output paths (user, December 19).** ComfyUI now reads inputs
from subfolders. The planned input layout is `Inputs\<Category>\<Name>\`:
`Sisters` and `Angels` by character, `Models` by person. Folders are flat
(no size subfolders) and files keep their source names. A loaded path such
as `Sisters/Drakness/<file>.png` then carries the category, name and source
ID that V2 naming reads. Output folder naming may differ and is reviewed
separately. The layout is not final until the user confirms it; the
generator and workspace adoption are owned by plan BS0b and BS8c, and the
first dynamic-naming trial is in Sovereign Test.

The filename loader, naming node, ST Folder Queue node and selected V2 stage
templates have since been promoted and are supported under BS8c. They handle
input identity, output paths and batching; they do not dynamically assemble
or substitute prompt content. Runtime prompt choices, choice export and the
embedded identity record (a proposal for the likeness lane) remain separate
design work.

### Dual-output workspaces: V2 at the root, static back door (December 21)

The user chose to adopt the filename-naming workflows (plan BS8c) one
workspace at a time, starting with Sovereign Test. The goal: build the
deploy path once, so later workspaces only flip a switch, and keep a
standard-node "back door" until the user retires it.

- **The repository stays standard-node only.** Generated workflows under
  `workflows/<set>/<Hero>/` keep using only core ComfyUI nodes. They are
  the back door's source and never depend on the custom node.
- **Deploy derives V2.** In a workspace with `"v2": true` in
  `workflows/workspaces.json`, deploy converts each workflow it writes at
  the workspace root: the loader becomes the filename loader, and the
  prefix node and the "ST Resolved Filename" preview are added. Since SC13
  (December 31) the prefix node keeps only its set's `group` (the first
  folder of the generated prefix), with the "Category and character
  folders" layout. Stage, label, character, engine and variant are saved
  blank and worked out at run time from the queue-time path stamp, the
  input and the model loaded (see the
  [filename prefix design](st-filename-prefix.md)). Before SC13 deploy
  filled `group`, `stage`, `label` and a named hero's `character`. Prompt,
  prefix, size, seed and denoise updates patch V2 files exactly as they
  patch static ones, and the shared conversion rule re-applies to the
  prefix node on each deploy. An existing static root workflow is
  converted in place after a backup, keeping its input and edits. Graphs
  without exactly one top-level loader and saver, such as text-to-image,
  stay standard at the root.
- **The back door is a generated mirror.** With `"static": true`, deploy
  also keeps a standard-node copy of every generated root workflow under
  `_static\`, at the same relative path. The leading underscore keeps it out
  of the by-name workspace index, so V2 and static twins never collide,
  and `pull` (which takes only `_custom`) never copies it into the
  repository. It is kept apart from `_custom` because deploy must manage it: it is
  created, patched, moved and removed (with backups) as the root changes.
  When the back door is first created, each copy is taken from the root
  workflow before conversion, so input selections carry over.
- **Switching off.** Turning `static` off makes the next deploy in that
  scope remove `_static` copies after backing them up; that is the sunset
  cleanup. Turning `v2` off makes deploy restore the standard graph at the
  root (the reverse conversion keeps the input and edits), which removes
  the custom-node dependency if it ever becomes a problem. Neither switch
  needs a generator change.
- **Supported tooling.** The node package and converter move from
  `prototypes/` into `tools/workflows/`. A supported command syncs the node
  into the V2 workspaces' `custom_nodes`, with a preview and backups. The
  input tools (reset, re-point, photo reconciliation, input sync and the
  likeness Gallery actions) accept the filename loader and cover `_static`.
- **Retired by this.** Sovereign Test `zz_V2` (the side-by-side trial) is
  backed up and removed once its root is V2. `zz_Workflows` (the original
  experiment) is retired in every workspace with its `workflows\_custom`
  mirror; the other `zz_` folders are reviewed with the user one at a time
  (plan BS8c7).
- **Workspace layout (December 2026).** Generated workflows sit at the
  workspace root by set; deploy keeps the stage templates in `_templates\`
  and the standard twins in `_static\`. Hand-made workflows live in
  `_custom\<Kind>\` (`Curated`, `Shots`, `Snaps`, or any kind the operator
  chooses), mirrored to `workflows\_custom\<Workspace>\<Kind>\`; the repo
  mirror is the master the operator prunes. (The `Snaps` kind keeps
  hand-saved workflows as they are; the planned `0_Edit/_snap` folder in
  [art prompt slots](art-prompt-slots.md) is different: its combinations
  become `data/art` presets.) Old `zz_` folders are legacy:
  never treated as generated, never deployed or pulled, and pull refuses a
  workspace that still has one. `deploy --all --prune-customs` moves them,
  and any `_custom` file the mirror no longer has, to
  `.sovereign\retired\custom-<stamp>\` (moved, never deleted), so the order
  on each machine is deploy with `--prune-customs`, then pull. December 23:
  with no `zz_` folders left, the user retired that migration; `zz_`
  folders are now simply left alone, and `--prune-customs` retires only
  `_custom` orphans.

A first draft of that identity record (`st_identity`) and the order of
work after Phase 1 went to Harbor on December 14 as a working alignment
draft, not a final design; see the
[identity record draft](../collab/_archive/completed/2026-12-10-art-base-sets-review/messages/20261215T035500Z-agent-988b0aa1a698-identity-record-draft.md).

### Prompt realization and runtime-choice prototype (December 22)

The shared slot vocabulary, labels and template skeleton for runtime
choices are proposed in [art prompt slots](art-prompt-slots.md)
(December 30).

The next art-workflow prototype must align with the supported V2 templates,
filename-naming nodes and folder queue, rather than treating the old V3
converted tree as the future workflow layout. Existing V3 runs remain
historical prototype evidence; new runs still write to disposable `tmp\`.

The user wants the system to preserve both prompt paths:

1. A fully server-generated prompt, with its declared data and template
   resolved before the workflow is saved.
2. A runtime-choice prompt where only deliberately declared tags/tokens are
   left for ComfyUI to substitute when the job is queued.

This is a requirement to investigate, not a selected implementation. The
prototype must not assume that all prompt assembly moves into ComfyUI or that
every tag is runtime-editable. The exact token schema, ownership of
substitution, prompt-section boundaries, workflow/set opt-in and behavior
when a token is missing remain open.

The prototype should explore dynamic selections for complex variations such
as poses and other declared choices, using the current templates and
data-driven choices. Static/server-generated output remains a compatibility
path. For the same selected values, the resulting prompt ordering and
output subdirectory/filename should agree with the static workflow. The
existing folder-queue node is an independent batching control, not a prompt
composer or token resolver.

Before implementation, record decisions and acceptance fixtures for:

- which source values and tags may remain unresolved at generation time;
- which component, pose and prompt-order rules stay server-owned;
- how ComfyUI receives and substitutes selected values without hand-copying
  curated text into workflow templates;
- how static, runtime-substitution and hybrid workflows are opted into and
  fall back to the supported standard-node/static path;
- how a choice maps to the same output folder and filename as its static
  counterpart; and
- how tests prove exact resolved values, intentional ordering, missing-token
  failures and compatibility without requiring a live render.

This work is held in the
[Workflow V2 prompts prototype plan](../plans/2026-12-22-art-workflow-v2-prompts-prototype.md)
(AT20, December 22). It starts on a separate branch after the base-set
Phase 1 exit, including the Harbor generation/deploy check. It does not
change the active Queue.

## Phase 1 decisions (December 14)

The user worked through the remaining Phase 1 questions one at a time.
These decisions supersede earlier text they contradict; historical
sections above stay as evidence. They approve direction, not schema
edits: each schema change is still approved when it is made.

| Area | Decision |
| --- | --- |
| Generator changes | G1 to G17 are the Phase 1 change list, with the refinements in this table |
| Selection | `when` selects broadly by default. Values within one trait are OR; different traits, and parent and child conditions, are AND. Traits are race, class, sex, element and structural `bodyType` (`humanoid`, `dragon`, `creature`), read from the card first, then the identity. `human` keeps its name and means humanoid |
| Sex sections | Override fields, `template` included; they never gate eligibility |
| Set membership | A character joins a set through a one-line `_hero.json` in its set folder holding its `identity` link (the v3 shape). Everything else in it (`shareWith`, necessary local deltas) is optional; scene picks live in `_scene_picks.json` beside the scenes (BS1g homes, December 23). It never lists recipes or copies identity or profile facts, so adding a recipe never edits it. Character pieces stay in `data/art/heroes` |
| Named sharing | See G6: `shareWith`, exact identity IDs, owner tree only, nearest wins, `self` narrows, not transitive, no set-file declaration |
| Static scope | Every workspace gets the full eligible static catalogue; no per-workspace allowlist or cap. Record actual output counts, and refresh time and storage when measured. Growth shows which choices V2 should make dynamic first; it is not promised that V2 already solves scale |
| Output paths | The AT13 subsection rule stays, applied against the full declared sibling set for each folder, so a single choice and the static batch get the same subdirectory and filename (V2 groundwork 3). Outputs that move because a declared sibling exists are explained deltas in each set's migration preview |
| Negative prompts | Lists, not always-append: absent inherits, a plain list replaces, `[]` clears, `"{{BASE}}"` splices the inherited list in place. Conversion writes `"{{BASE}}"` wherever today's append is relied on, so settled prompts do not change. Dropping `eye_neg` and `skin_neg` from the male `alpha-prime-ordered-crouch` is approved. Any other cleanup goes through a review pass that lists exact sources, affected outputs and before/after diffs, approved case by case; no blanket removal |
| Drakn Bound | Receive every eligible early-phase workflow, `0_Edit` included |
| Non-human bodies | A shared `creature` base is the future home of Leviathan, Granite and Stone Sentinel; Titan stays open with BS6f. Neither is part of the first implementation slice |
| Kits | Inventory every kit value as an aid for preparing new art (not a generator input), then delete all 32 `_kits` with the scaffolds at Phase 1 exit |
| Audit review | The user reviews every flagged audit item plus representative samples per disposition; the remaining rows are accepted on the report's stated reasons |
| Authoring reference | A hard BS1d entry gate: one page giving each field one owner, spelling, legal levels and merge rule. A real conflict it finds is raised as one concrete question, not resolved by inventing a field or a second selection system |
| Drift rationalization | Ongoing during base-sets work and beyond: when a trait, tag, key or schema spelling is an obvious duplicate or alias of the same meaning, normalize it to one canonical spelling in the same change and record it in the audit. Prompts should stay the same or similar; any prompt change must be expected and explained. Repeated prompt wording or anchors are not de-duplicated mechanically. A normalization that changes meaning or eligibility is one concrete question to the user |

### Decide when a set needs it

Phase 1 stays lean. The rules above are enough to build Sovereign Test
and migrate the first sets; other edge cases are not designed up front.
Build only what current data needs. When a migrating set meets a case the
rules do not cover, that set stops and the case comes back as one concrete
question with the real files in front of the user. Deferred this way:

- sharing cases beyond the G6 rule (relationship tokens such as `rival`
  need an approved identity field first);
- the creature base and Titan (BS6f);
- negative-prompt cleanup beyond the approved crouch fix;
- tuning warning tiers and orphan-piece noise (plain warnings until they
  prove noisy);
- card-driven art expansion (BS6a);
- Workflow V2, its identity record and dropdowns (BS8).

## Open design questions

- **Retiring per-hero copies.** Selected December 10: per-hero copies that
  a base now provides are deleted as their set migrates (BS5a), and losing
  their git history is accepted ("losing git history is fine when they are
  deleted"). Each set's deletion is previewed and approved with its
  migration.
- **Set composition file.** Selected December 10: `_sets/<group>/<group>.json`
  (above), so set-specific recipes sit beside the set's definition.
- **Expansion identity.** Prototype answer: above; it agrees with
  `source_naming` and nested outfit folders.
- **Selection.** Superseded December 11: workflow/folder `when` conditions
  plus character-local sources, without recipe subscription lists; see
  [trait-driven selection](#trait-driven-selection-december-11).
- **Per-hero values.** Selected (round 8): signature content stays with the
  hero. Revised December 11: rotation picks stay as curatable character
  overlays and converge only where the user curates (decision 6).
- **Sex-specific templates.** `template` differs in 1,051 files. Selected
  December 14: a sex section overrides fields, `template` included, and
  never gates eligibility (self-review S7).
- **Catalog recipes.** Current selection uses workflow/folder traits for
  every phase, with explicit item and pose expansion. Historical full
  catalogs and later-phase rotations remain comparison evidence, not
  per-character subscription rules.
- **Scale.** Full catalogs take sources from about 10,655 to about 41,668,
  roughly 3.9 times (the analysis table above), with workflows growing
  similarly. A full refresh already takes 8.6 minutes for 16,538
  workflows, so the refresh-speed options in the plan's BS4a
  (prompt dependency tracking, faster deploy comparison) become
  prerequisites. Selected December 14: each workspace installs the full
  eligible static catalogue, with no per-workspace allowlist or cap; the
  measured growth points V2 at the choices to make dynamic first.
- **Low-fit phases.** Selected (round 8): 5_Scenes becomes base recipes
  plus hero adaptations and signature recipes; 1_Alpha is settled by the
  pose catalog.
- **Non-human sets.** Selected (round 10): Elder Dragons get a `dragon`
  base driven by the element table; Sovereign Dawn card art becomes
  card-driven expansion; Drakn Bound join the human base with a light
  profile. Selected December 11: the Sovereign Territories brand is its own
  subject, independent of characters and classes (see the
  [standardisation prototype](#standardisation-prototype-v2-december-11)).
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
   the `_kits` redesign. Drafted December 10 as the
   [base sets plan](../plans/_archive/completed/2026-12-10-art-base-sets.md), archived December 30 when Phase 1 closed.
