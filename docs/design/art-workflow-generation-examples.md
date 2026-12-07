# Source-driven art pipeline: sample representation

**Status:** WFP1 user-selected design, December 6, 2026. Examples and preview
shape only; no source moves, generation, cleanup, adoption or deployment
were performed.

The [design](art-workflow-generation.md#selected-decisions-december-6-2026)
owns the rules; the
[plan](../plans/2026-12-03-source-driven-art-pipeline.md#december-6-wfp1-closeout-and-wfp2-inventory)
owns evidence, residuals and approval gates. Current-file observations below
come from the read-only WFP2 inventory at `df24ac3d08`.

## Three independent paths, one source authority

| Path | Authority | Effect of an ordinary source-family move |
| --- | --- | --- |
| Source JSON | Actual author-maintained source directory and filename | Source moves in Git. |
| Generated prompt and repo graph | Canonical filename; flat group/optional division/Hero prompt namespace and existing engine/group/Hero graph namespace | Directories and names stay fixed. |
| Installed workflow | Actual source directory relative to group root, plus engine workflow filename | Every matching home follows the source move, with the same relative path. |
| Rendered output prefix | Source-derived directory, shared subsection rule and engine workflow stem | Future output prefix changes; existing images/videos stay untouched. |

A selector chooses coverage, not a placement mapping. Drakn Sisters selects
`drakn-sisters`; Drakness selects `drakn-sisters\drakness`. Both produce
`drakness\...` beneath their workflow roots. An Angelica-only selection of
`angel-primes\female\angelica` similarly retains `female\angelica\...`,
just as Angel Primes does. Overlapping selections in one home produce one
intended copy per variant.

## Current paired source example

These are real existing source/intermediate files, not migrated examples.

### Art

```text
Source:
data\art\_sets\drakn-sisters\drakness\5_Scenes\glamour\drakness-scene-staged-enchanted-evening.json
artId: drakness-scene-staged-enchanted-evening

Declared output / current prompt:
prompts\drakn-sisters\Drakness\5_Scenes\glamour\Drakness_Scene_Staged_EnchantedEvening.txt

Current Qwen repo graph:
workflows\drakn-sisters\Drakness\Drakness_Qwen_Scene_Staged_EnchantedEvening.json

Current repo SaveImage prefix:
drakn-sisters/Drakness/5_Scenes/glamour/Staged-EnchantedEvening/Drakness_Qwen_Scene_Staged_EnchantedEvening
```

### Video

```text
Source:
data\animation\_sets\drakn-sisters\drakness\7_Video\glamour\drakness-video-staged-enchanted-evening.json
animId: drakness-video-staged-enchanted-evening
source.artCard: the art source above

Current derived prompt:
prompts\drakn-sisters\Drakness\7_Video\glamour\Drakness_Video_StagedEnchantedEvening.txt

Current MiniMax repo graph:
workflows\drakn-sisters\Drakness\Drakness_MiniMax_Video_StagedEnchantedEvening.json

Current repo SaveVideo prefix:
drakn-sisters/Drakness/7_Video/glamour/StagedEnchantedEvening/Drakness_MiniMax_Video_StagedEnchantedEvening
```

Current installed paths, relative to each workspace's
`ComfyUI\user\default\workflows` root, were individually confirmed:

| Home | Art | Video |
| --- | --- | --- |
| Drakn Sisters | `Drakness\5_Scenes\glamour\Drakness_Qwen_Scene_Staged_EnchantedEvening.json` | `Drakness\7_Video\glamour\StagedEnchantedEvening\Drakness_MiniMax_Video_StagedEnchantedEvening.json` |
| Drakness | `5_Scenes\glamour\Drakness_Qwen_Scene_Staged_EnchantedEvening.json` | `7_Video\glamour\StagedEnchantedEvening\Drakness_MiniMax_Video_StagedEnchantedEvening.json` |

The actual roots are under
`B:\Comfy-Desktop\ComfyUI-Installs\<home>\ComfyUI\user\default\workflows`.
Current installed paths do not implement the selected common layout. The
standard uses the actual lowercase source folder (`drakness`), not the
display Hero name (`Drakness`).

## Exact standard fixtures

These values apply the
[naming and identity standard](art-workflow-generation.md#naming-and-identity-standard-december-6)
to real sources at `df24ac3d0`. A read-only script produced them; rule 6
subsections come from the current subsection algorithm applied to canonical
names. No source was renamed and nothing was generated. Group and
source-directory casing come from the actual folders. Repository FireRed
graphs stay under the current `workflows\.test\firered` engine root.

### Names and intermediates

| Source (`data\art\_sets` or `data\animation\_sets`) | Prompt | Workflow(s) |
| --- | --- | --- |
| `angel-primes\female\angelica\1_Alpha\1_Prime\angelica-alpha-prime.json` | `Angelica_Alpha_1_Prime.txt` | `Angelica_Qwen_Alpha_1_Prime`, `Angelica_FireRed_Alpha_1_Prime` (unchanged) |
| `...\1_Prime\angelica-alpha-prime-3qg.json` | `Angelica_Alpha_1_Prime_3QG.txt` | `Angelica_Qwen_Alpha_1_Prime_3QG` (unchanged) |
| `...\1_Alpha\2_Bare\base\angelica-alpha-bare-base.json` | `Angelica_Alpha_2_Bare_Base.txt` | `Angelica_Qwen_Alpha_2_Bare_Base` (was `..._2_BareBase`) |
| `...\1_Alpha\4_Outfits\celestial\core\angelica-alpha-outfit-celestial-core-a.json` | `Angelica_Alpha_4_Outfit_Celestial_Core_A.txt` | `Angelica_Qwen_Alpha_4_Outfit_Celestial_Core_A` (was `..._4_Outfits_CelestialCore_A`) |
| `sovereign-females\female\1_Alpha\1_Prime\female-alpha-prime-ar.json` | `Female_Alpha_1_Prime_Ar.txt` | `Female_Qwen_Alpha_1_Prime_Ar` (was `..._AR`) |
| `drakn-sisters\drakness\5_Scenes\glamour\drakness-scene-staged-enchanted-evening.json` | `Drakness_Scene_Staged_Enchanted_Evening.txt` | `Drakness_Qwen_...`, `Drakness_FireRed_Scene_Staged_Enchanted_Evening` (FireRed was `..._Staged_EnchantedEvening`) |
| `drakn-sisters\drakness\7_Video\glamour\drakness-video-staged-enchanted-evening.json` | `Drakness_Video_Staged_Enchanted_Evening.txt` | `Drakness_MiniMax_Video_Staged_Enchanted_Evening` |
| `sovereign-territories\sovereign-territories\brand\icon\sovereign-territories-brand-icon-earth.json` | `SovereignTerritories_Brand_Icon_Earth.txt` | `SovereignTerritories_Qwen_Brand_Icon_Earth` |

Prompts are flat under `prompts\<group>\[<division>\]<Hero>\`, for example
`prompts\angel-primes\female\Angelica\Angelica_Alpha_1_Prime.txt`.
Workflows stay flat under `workflows\<group>\<Hero>\`.

### One-time source renames

| Current source | Standard source | Resulting name |
| --- | --- | --- |
| `drakn-bound\zephyr-galeheart\1_Alpha\zephyr-x-pose.json` | `zephyr-galeheart-x-pose.json` | `ZephyrGaleheart_Qwen_X_Pose` (Hero was `Zephyr`) |
| `sovereign-dawn\workers\card\worker-carpenter-card.json` | `workers-card-carpenter.json` | `Workers_Qwen_Card_Carpenter` (prompt unchanged) |
| `sovereign-females\female\1_Alpha\1_Prime\female-alpha-prime.json` | `female-alpha-prime-audition.json` | `Female_Qwen_Alpha_1_Prime_Audition` (unchanged; avoids the retained reference prompt `Female_Alpha_1_Prime.txt`) |
| `sovereign-dawn\units\card\unit-coral-longbowman-card.json` | `units-card-coral-longbowman.json` | `Units_Qwen_Card_Coral_Longbowman` (was `Units_Card_CoralLongbowman`) |

The same patterns cover all 50 Drakn Bound files and 174 Sovereign Dawn
cards (including 14 equipment cards). Renaming changes `artId`, and the
same change rewrites references.
No alias remains.

### Installed path and render prefix

The installed path is the source path below the group root. The prefix adds
the group, retained subsection and workflow name.

| Workflow | Installed (relative to the workflow root) | SaveImage/SaveVideo prefix |
| --- | --- | --- |
| `Angelica_Qwen_Alpha_1_Prime` | `female\angelica\1_Alpha\1_Prime\` | `angel-primes/female/angelica/1_Alpha/1_Prime/Angelica_Qwen_Alpha_1_Prime` |
| `Angelica_Qwen_Alpha_1_Prime_3QG` | `female\angelica\1_Alpha\1_Prime\` | `angel-primes/female/angelica/1_Alpha/1_Prime/3G/Angelica_Qwen_Alpha_1_Prime_3QG` |
| `Angelica_Qwen_Alpha_2_Bare_Base_Crouch` | `female\angelica\1_Alpha\2_Bare\base\` | `angel-primes/female/angelica/1_Alpha/2_Bare/base/Crouch/Angelica_Qwen_Alpha_2_Bare_Base_Crouch` |
| `Drakness_Qwen_Scene_Staged_Enchanted_Evening` | `drakness\5_Scenes\glamour\` | `drakn-sisters/drakness/5_Scenes/glamour/Staged-Enchanted-Evening/Drakness_Qwen_Scene_Staged_Enchanted_Evening` |
| `Drakness_Qwen_Scene_Glamour` | `drakness\5_Scenes\glamour\` | `drakn-sisters/drakness/5_Scenes/glamour/Drakness_Qwen_Scene_Glamour` (base workflow; see rule 6) |
| `Drakness_MiniMax_Video_Staged_Enchanted_Evening` | `drakness\7_Video\glamour\` | `drakn-sisters/drakness/7_Video/glamour/Staged-Enchanted-Evening/Drakness_MiniMax_Video_Staged_Enchanted_Evening` |
| `ZephyrGaleheart_Qwen_Alpha_1_Prime` | `zephyr-galeheart\1_Alpha\1_Prime\` | `drakn-bound/zephyr-galeheart/1_Alpha/1_Prime/ZephyrGaleheart_Qwen_Alpha_1_Prime` |

Art and video now share one subsection format: the video subsection changes
from `StagedEnchantedEvening` to `Staged-Enchanted-Evening`. A Drakness home
selecting `drakn-sisters\drakness` installs the same files at
`5_Scenes\glamour\` and `7_Video\glamour\`. A selector removes a leading
selected path; it never remaps destinations.

### Semantics fixtures

| Source | Current name predicate | Standard (source folder) |
| --- | --- | --- |
| FireRed `1_Alpha\1_Prime\angelica-alpha-prime-3qg` | Face lock (`_Alpha_1_Prime` in stem) | Face lock (under `1_Prime`); identical for every FireRed item |
| `1_Alpha\2_Bare\base\angelica-alpha-bare-base` | First shot (`_Alpha_2_BareBase`) | First shot (under `2_Bare\base`) |
| `1_Alpha\1_Prime\ordered\angelica-alpha-prime-ordered-audition` | Not a first shot | First shot; 1 of 35 listed deltas |
| Female `3_Footwear\barefoot\female-alpha-barefoot-prime-input-a` | `output` gives `Female_Alpha_3_Barefoot_Prime_A`; exact-name `inputRoleOverrides` -> `prime` | Renamed to `female-alpha-barefoot-prime-a`, so the name stays `Female_Alpha_3_Barefoot_Prime_A`; override deleted; LoadImage pre-fill follows the footwear folder (`bare`), and the user picks the image |
| `2_Studies` FireRed test workflow (94 total) | Eligible because the file exists | Not eligible; cutover removal unless the phase is added |

## Move, rename and orphan examples

The following scenarios start AFTER the approved cutover, not from today's
runtime.

| Change | Intermediates | Installed result in both homes | Old-file treatment |
| --- | --- | --- | --- |
| Art family `glamour` becomes `themes`, filename unchanged | Same flat prompt/repo graph paths and names; graph prefix content changes | `drakness\5_Scenes\themes\Drakness_Qwen_Scene_Staged_Enchanted_Evening.json` | Reconcile the proven managed predecessor with a verified backup. |
| Video family `glamour` becomes `themes`, filename unchanged | Same flat video prompt/repo graph paths and names; prefix content changes | `drakness\7_Video\themes\Drakness_MiniMax_Video_Staged_Enchanted_Evening.json` | Same ownership/recovery rule; no media exception. |
| Art renamed to `drakness-scene-staged-moonlit-evening.json` (a new identity) | New `Drakness_Scene_Staged_Moonlit_Evening.txt` and `Drakness_Qwen_Scene_Staged_Moonlit_Evening.json`; old generated names removed by exact reconciliation | New workflow in the source-derived folder | References are rewritten in the same change. The old deployed copy is an audit candidate, not silently adopted. |
| Source disappears | A complete valid owned scope may identify obsolete generated outputs | Installed copy is a retirement/audit candidate | No automatic removal-only deployed retirement. |
| One workspace selection is removed; source remains | Keep the source's shared generated intermediates | That home's installed copy is an audit candidate; other homes are unaffected | Workspace selection alone cannot make repository generation obsolete. |
| Complete valid filtered source scope | Reconcile only that scope's proven generated outputs | Process selected variants/homes | Omitted siblings remain untouched; filtering is not itself an invalid scan. |
| Invalid/partial source scan | Hold invalid work; do not treat omissions as obsolete | Explicit per-item/per-home hold | No cleanup justified by an incomplete scan. |

A folder move keeps the filename, so stem-based references (`poseSource`,
`source.artCard`) stay valid. Only a rename rewrites references. A family
move changes the embedded save prefix and sibling subsections, so repository
graph content changes even when paths stay fixed. The preview shows those
diffs. Existing rendered outputs are never moved.
## Protected files and audit candidates

Both ordinary Angelica exceptions were confirmed to exist and remain protected:

```text
B:\Comfy-Desktop\ComfyUI-Installs\Angel Primes\ComfyUI\user\default\workflows\female\Angelica\1_Alpha\2_Bare\Angelica_Qwen_Alpha_2_Bare.json
B:\Comfy-Desktop\ComfyUI-Installs\Angel Primes\ComfyUI\user\default\workflows\female\Angelica\1_Alpha\2_Bare\Angelica_FireRed_Alpha_2_Bare.json
```

They do not acquire automatic ownership or source-derived relocation merely
because their names look generated. The separate protected shot copy,
all `zz_`, curated/reference material and the Female custom video example
also remain outside default generated cleanup.

WFP2 currently found 80 Angel Primes `NeutralBase` copies: 40 Qwen and
40 FireRed. Their earlier user-identified cleanup intent does not authorize
this session to remove them. They need a separate exact preview and apply
approval. Extra stale repo FireRed outputs need role-aware generated-scope
classification; do not apply a generic basename deletion to special trees.

## Required real preview rows

The coordinator must show, for each source/engine/home variant:

| Field | Required content |
| --- | --- |
| Source | Kind, filename stem (identity), actual source path and relevant references. |
| Intermediates | Current and proposed prompt/workflow paths and names, including unchanged paths and obsolete generated outputs. |
| Destination | Home identity and every actual current copy; desired source-relative path; available/unavailable state. |
| Behavior | Old/new save prefixes, affected sibling prefixes, selected inputs and managed-field differences. |
| Classification | New, unchanged, managed rename/move, generated orphan, deployed audit candidate, unknown/manual/protected, collision or invalid. |
| Action | Create/update/move/remove-generated/retain/hold; evidence, exact block reason and required approval. |
| Recovery | Expected backup/transaction scope for applied changes; never a success-shaped missing-home fallback. |

The preview is read-only, including no log/receipt/metadata files.
The approved operation must revalidate actual state before mutation.

## Simplicity check

- One automatic source-derived layout; no per-workflow placement entries.
- One general name formatter; no legacy filename aliases.
- Normalize nonconforming sources once instead of maintaining name translations.
- Filename stem is identity; references name a stem; no ID registry, alias or
  history inference.
- One flat prompt cutover; no remembered old family-storage state.
- One coordinator; manual mode before separately enabled watcher mode.
- Exact generated ownership/scope cleanup, not indiscriminate directory deletion.
- Workspace manifests record successful deployment, not desired placement.
- Specific protected/manual exceptions are visible; unknown files are not adopted.
- Folder moves keep identity and are cheap; a rename is a new identity
  that rewrites references in the same change.
- Name-dependent behavior comes from source folders and engine phases,
  not name predicates or per-name overrides.
- Git rename continuity is optional; correct source semantics and current
  dependency validation are not.
- No schema changes, migration, generation, workspace writes, renders or
  commit/push are authorized by approving these examples.
