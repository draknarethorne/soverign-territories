# Art base sets: authoring reference (draft)

**Status:** draft, December 14, 2026. The BS1d entry gate in the
[art base sets plan](../plans/2026-12-10-art-base-sets.md): the target
authoring contract for Phase 1. Production generators and schemas do not
implement it yet; each new schema key is approved when it is added. The
[design](art-base-sets.md#phase-1-decisions-december-14) owns the
rationale; this page owns the field list. Keys are taken from the v3
converted tree (`_local\evidence\prototype-v3d\out_pipeline\art`), with the v3e
changes noted.

## Where things live

| Path | Holds | Never holds |
| --- | --- | --- |
| `data/art/_base_sets/<base>/` | Shared recipes, folder `_defaults.json`, the pose catalogue `poses.json` | Character pieces or names |
| `data/art/_sets/<group>/<group>.json` | The set file: `kind`, `bases`, `requiredTraits`, `setDefaults`, `subject` | Hero lists, sharing, recipe lists |
| `data/art/_sets/<group>/<phase>/...` | Set-specific recipes and folder `_defaults.json` | Character pieces |
| `data/art/_sets/<group>/<hero>/_hero.json` | Set membership (`identity`), plus optional `scenePicks` and `shareWith` | Recipe lists, copies of identity or profile facts |
| `data/art/_sets/<group>/<hero>/<phase>/...` | Character-local recipes: standalone, replace or `extends` | Shared recipes meant for others |
| `data/art/heroes/<group>/.../<hero>.json` and `<hero>/` | The hand-curated identity (traits in `profile`, six `art.default*` fields) and the character's own reusable pieces | Workflows |

Adding a character: its identity plus a one-line `_hero.json`
(`{"identity": "data/art/heroes/<group>/<hero>.json"}`). Adding a shared
recipe or pose edits no character file.

## Selection

| Key | Levels | Meaning | Combination |
| --- | --- | --- | --- |
| `when` | Recipe, folder `_defaults.json`, catalogue item, pose | Trait filter: `race`, `class`, `sex`, `element`, `bodyType` (`humanoid`, `dragon`, `creature`). Values come from the card, then the identity `profile`; unknown values are errors | OR within a trait; AND across traits; a child's `when` is ANDed with every ancestor's. An explicit pose `when` is binding |
| `requiredTraits` | Base file, set file | Traits each character must carry | Union of base and set. A missing one warns once per character and fails `--check` for cast sets; non-required absent traits are quiet |
| `shareWith` | `_hero.json`, phase or subfolder `_defaults.json`, one recipe, all in the owner's tree | Exact identity IDs that also receive the owner's local recipes; `self` restores owner-only | Nearest declaration replaces those above it; not transitive. v3 spells it `character` (renamed in v3e) |
| Location | Character folder | A recipe in a character folder belongs to that character | No `when` needed |

Precedence for one recipe family: the recipient's own recipe, then a
named share, then the set, then the base.

## Recipe and defaults keys

All of these merge through one shared rule, nearest wins: recipe over its
folder `_defaults.json` chain, over the set, over the base. `inherit:
false` on a recipe stops folder defaults reaching it.

| Key | Levels | Merge |
| --- | --- | --- |
| `template` | Recipe, defaults, sex section | Replace |
| `components` | Recipe, defaults, sex section, pose | By slot name, keeping slot order; `null` removes a slot. A list value is a fallback list: the first piece that exists for the character |
| `female`, `male` | Recipe, defaults | Sex section: overrides any field above, `template` included. Never gates eligibility |
| `extends` | Character-local recipe, piece | Splices the parent: text uses `{{BASE}}` or a leading `+`; lists replace unless they contain `"{{BASE}}"` |
| `negatives` (pieces) | Piece | List rule: absent inherits, a plain list replaces, `[]` clears, `"{{BASE}}"` splices. Conversion writes `"{{BASE}}"` where today's append matters |
| `poses` | Recipe, defaults | `"all"` or a list of catalogue names; folder defaults cascade, so a new catalogue pose reaches every folder that declares `"all"` |
| `posed` | Recipe | What every re-posed variant changes (for example the frame) |
| `items`, `itemRecipe`, `itemSlot`, `itemAudience` | Defaults | Item expansion: a glob of pieces, the per-item recipe name, the slot it fills and whether item `sex` tags filter the audience. Exclusions sit under `items`, never as a top-level subscription list |
| `fill` | Shared recipe | Fields each character should supply; missing keeps the default and notes "should curate" |
| `fallbackOutput` | Recipe with a fallback list | The honest output name when the shared fallback resolves (for example `stiletto-pumps`, not `signature`) |
| `tableRecipe` | Set or base scene recipe | G16 lookup: table, section, key (`element`, `class` or `profile.alignmentRank`) |
| `scenePicks` | `_hero.json` | The character's own picks for table scenes; their only home |
| `setDefaults` | Set file | Per-slot templated defaults for listed folders, with `fallback` and `fallbackByElement` (Angel wings and drift) |
| `kind`, `stage`, `denoise`, `figureProfile`, `keyDetails`, `poseSource`, `overrides`, `workflowMode`, `finish`, `notes`, `heroArt`, `artId`, `customAnchors`, `component` (one whole reusable piece, such as a motion) | Recipe, defaults | Existing [art-card schema](../../data/art/_schema/art-card.schema.json) fields; replace |
| Any other string key (`name`, `edit_name`, `aesthetic`, `size` ...) | Recipe, defaults, pose `fields` | Template token; replace |

Unchanged identity behaviour: the six `art.default*` fields and their
precedence in `gen_prompt.py` stay exactly as today (G17).

## Pose catalogue

`_base_sets/<base>/poses.json` maps a pose name to `suffix`, optional
`components` (pose slots only: `view`, or `pose` and `expression`) and
optional `fields` (labels). `primary` has an empty suffix. A pose never
sets the frame; a frame difference is the recipe's `posed` block. Each
pose's suffix is the stable choice token for output names and, later,
Workflow V2 dropdowns.

## Outputs

One assembler returns the ordered prompt, provenance and the full output
path. Names come from `source_naming`; siblings in one output folder are
placed by the AT13 subsection rule against the full declared sibling set,
so a single choice and the static batch agree. A borrowed recipe adds
`-as-<owner>`. Every workspace gets the full eligible static catalogue.

## Known gaps (v3e or later)

Obvious naming drift found along the way (trait, tag or key aliases) is
normalized to the single spelling on this page and recorded in the audit;
see [drift rationalization](art-base-sets.md#phase-1-decisions-december-14).

- The v3 tree spells sharing `character`; v3e renames it to `shareWith`.
- 58 converted files reference new shared pieces by scratch paths
  (`_local/evidence/prototype-v3d/...`); the migration output must use their
  `data/art/...` home. v3e checks this.
- 39 `-3qg`, `-3qr` and `-crouch` files remain in `_base_sets/human`
  because they differ from their primary by more than the catalogue
  `view` (for example `alpha-prime-3qg` adds background, lighting, camera
  and `poseSource`). v3e folds them through a `posed` block where the
  prompt stays exact and reports the rest. Three Sovereign Test copies
  remain as test material.
- `setDefaults` and a set-level folder `_defaults.json` with a fallback
  list overlap. `setDefaults` stays for Phase 1 because it is proven;
  which layer owns such defaults is Phase 2 step 1.
