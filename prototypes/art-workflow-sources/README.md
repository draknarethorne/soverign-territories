# Art workflow-source prototype

This is prototype code, not tooling. It models the trait-driven workflow
sources described in the [art base sets design](../../docs/design/art-base-sets.md):

- add a workflow once and it generates wherever it belongs;
- shared sources are selected by character traits (race, class, sex,
  element, body type);
- a source in a character folder belongs to that character unless it names
  other characters to share it with;
- poses use `"all"`;
- a trait mismatch warns and never removes a workflow.

The code reads `data/art`, `data/animation` and the production naming rule
read-only. It writes only under the scratch folder. It does not change data,
schemas, generators or ComfyUI workspaces.

It is kept because the same logic will drive the planned one-time upgrade of
`data/art` and `data/animation` and the generator changes that support the
new structure. That work is owned by the
[art base sets plan](../../docs/plans/2026-12-22-art-base-sets-phase-1a.md).

## Scratch location

[scratch.py](scratch.py) defines `ROOT`, the repository, and `SCRATCH`, the
output folder. New runs remain disposable scratch:

- `SCRATCH` defaults to `tmp\base_model`, which is ignored.
- To get a clean, independent run, set `ART_PROTOTYPE_SCRATCH` to another
  ignored folder under `tmp\`.
- Historical run outputs selected for future prototype work are retained
  under `_local\evidence\prototype-*`; they are not scratch destinations and
  are not shared by Git. V3b's accepted V3a parity baseline is read from
  `_local\evidence\prototype-v3a\out_pipeline\_analysis\selections`.

## Run

Run the full chain from the repository root. It takes about twenty minutes,
most of it in `pipeline_model.py`:

```powershell
$env:ART_PROTOTYPE_SCRATCH = "$PWD\tmp\prototype-v3b"   # optional
python prototypes\art-workflow-sources\model.py
python prototypes\art-workflow-sources\items.py
python prototypes\art-workflow-sources\later_model.py
python prototypes\art-workflow-sources\traits_model.py
python prototypes\art-workflow-sources\pipeline_model.py
python prototypes\art-workflow-sources\pipeline_model.py --check
python prototypes\art-workflow-sources\naming_check.py
python prototypes\art-workflow-sources\drift_inventory.py
python prototypes\art-workflow-sources\v3d_audit.py
```

To show that parity holds without absorbing repetition (v3b), run the same
chain again into another scratch folder with `$env:V3B_ABSORB = "0"`. Absorption
is the last tree step, so everything else is the same.

`pipeline_model.py` refuses to overwrite an existing `out_pipeline` folder.
Delete that folder, or choose a new scratch folder, before rebuilding it.
`--check` re-expands the written tree and verifies it without writing. It
also fails on any diagnostic ERROR or on a cast-set character that is missing
a required trait.
Every step exits 0 when its proofs hold. `pipeline_model.py` also fails if
any output that differs from production, or any selection that changed since
the accepted v3a build, has no known cause.

| Script | Role |
| --- | --- |
| `model.py` | Factors phases 0 to 3 into one human base with sex sections, folder defaults and a pose catalog; proves parity (`out`) |
| `items.py` | Replaces per-garment outfit files with wardrobe item lists (`out_items`) |
| `later_model.py` | Factors phases 4 to 7 (wardrobe, scenes, finish, video) into base, set and hero layers; proves parity (`out_later`) |
| `traits_model.py` | v1 trait selection (`out_compatibility`); `pipeline_model.py` imports its resolver and compares against its output. Required in the chain |
| `pipeline_model.py` | v2/v3a model: character folders, named sharing, catalog families, brand subject, standardisation, proofs and analysis (`out_pipeline`) |
| `v3_rules.py` | v3a selection and diagnostic rules: sex-split defaults, outfit audience, video scope, trait vocabulary, required traits, honest names, diagnostics by cause and the `--check` gate |
| `v3_heroes.py` | v3a hero and identity rules: labelled overlay identities, celestial frame reduction, heels split, Angel set defaults, slug checks, orphan pieces, rename map, element variety; v3e `data/art` homes for new shared pieces |
| `v3_proofs.py` | v3a goal #1 acceptance proofs and rule proofs. Each counts the character files it touched; fixtures are temporary |
| `v3b_decisions.py` | v3b follow-up decisions: female tags (scratch tag overlay), Drakn Bound folder renames (pending-rename overlay), base video retirement, celestial notes |
| `v3b_scenes.py` | v3b G16 scenes and v3c shared table lookups: set recipes look up scene data by element, class or alignment rank |
| `v3b_absorb.py` | v3b absorption of exact repeats of the Angel set defaults (the last tree step), with a regeneration proof |
| `v3c_scenes.py` | v3c Angel fallbacks, celebration/realm/haunt table conversion, scene picks and overlap/regeneration proofs |
| `v3b_retire.py` | v3b G15 retirement checks: kit values, unused custom policies, scaffold-written hero pieces, scaffold reference inventory |
| `v3b_parity.py` | v3b explained parity: every changed, added, removed or moved output by cause, and selections changed since v3a |
| `v3b_phase2.py` | v3b Phase 2 candidate report (read-only) |
| `v3b_reports.py` | Writes the v3b reports and fails the build on any unexplained output |
| `v3e.py` | v3e December 14 decisions: drift rationalization, pose-variant folding with a full manifest check, leaked-path, notes, negatives and kit/scaffold reports, propagation and single-choice proofs |
| `naming_check.py` | Applies the production naming rule to every production source and every output |
| `drift_inventory.py` | Groups production sources by normalised item and lists drifted copies and retire candidates |
| `v3d_audit.py` | v3d read-only HTML audit of a finished chain: deltas, fixes, misalignment, scene conversions and a file-by-file review with reasons and JSON diffs |
| `later.py`, `e2e.py` | Early read-only surveys of phases 4 to 7, kept for reference |

## v3a decisions applied

The December 12 review decisions are applied in the converted tree only:

- Base wardrobe defaults are split by sex: female-coded jewelry, bare feet
  and gowns sit in the `female` section and never reach males.
- Outfits carry no folder-wide sex gate; only sex-specific items carry `sex`.
- An explicit pose `when` is binding; a pose without one reaches everyone.
- A video goes wherever its scene goes, including borrowed `-as-<owner>`
  scenes. Elsewhere it is not applicable (info). A scene that exists nowhere
  is an error.
- Each base and set declares its required traits (`requiredTraits`). Only a
  missing required trait warns.
- Sovereign Test's Sarazin and Nizaras get an element and a class through
  labelled overlay identities in `out_pipeline\_identities\`. The production
  identity files are not edited, and `simulatedTraits` is gone.
- `heels/signature` is kept only for the Drakn Sisters who own signature
  heels. Everyone else gets `heels/stiletto-pumps`.
- `angel-primes` declares wings and elemental drift once, as templated set
  defaults with element-keyed shared fallbacks.
- The 40 per-Sister celestial wrappers become 4 shared frames that read
  `{HERO_DIR}/armor/celestial-design.json`.
- The generic heroes `female` and `male` become `evette` and `kris`. Hero
  pieces stay in `data\art\heroes`. (Reversed December 14 and dropped in
  v3e: the generic heroes keep `female` and `male`.)

## v3b decisions applied

The v3a follow-up decisions, again in the converted tree only:

- Female-looking outfit items with no sex tag are tagged `female` through a
  scratch tag overlay (`out_pipeline\_overlays\item-tags.json`). Their
  explicit outfit recipes get a `female` gate. Robes and other unisex items
  stay untagged and are listed for review.
- The 10 short Drakn Bound piece folders are renamed to their slug folders
  in the rename map. Recipes reach the pieces through `{HERO_DIR}`. Until data
  moves, a pending-rename overlay maps the new paths back to production paths
  for rendering.
- The base videos `domain`, `elegant-casting` and `battle` are retired. The
  set videos that used them as a frame keep the same content inline.
- The plate-armor notes dropped from the celestial frame are proposed in each
  Sister's `celestial-design.json` copy under `out_pipeline\_hero-piece-edits\`.
- G16: the character scenes generated from `scene-recipes.json` become set
  recipes (`tableRecipe`). Angel recipes cover domain, duty and quiet. Sister
  recipes cover domain and craft. Each recipe looks up its fields at generation:
  domain by element, craft by class, and duty and quiet by the identity's
  `profile.alignmentRank`. The scaffold's per-character picks (background and
  a few boots or robes) sit once in `_hero.json` as `scenePicks`. Every scene
  card is regenerated identically before the files go. A character without
  the hero pieces a row names, such as a new Angel without signature armour
  or circlet, gets that scene as not applicable (INFO) in v3b.
- Absorption, the last step: character files that repeat the Angel wings or
  drift set default exactly lose that entry. A file left with only `extends`
  is removed. Every character is regenerated identically.

## v3c decisions applied

- An identity-only new Angel gets the blessing, domain and garden scenes.
  Missing hero-only wearing, headwear and jewelry slots are omitted; shared
  defaults, including white wings, still apply. The newcomer gets no
  character `scenePicks`.
- Celebration (32), realm (50) and haunt (10) character scenes become four
  group table recipes. Celebration rows use the existing set-specific scene
  when present, otherwise the human-base scene; per-character differences
  live once in `_hero.json` as `scenePicks`.
- In `_local\evidence\prototype-v3c-accepted`, all 92 converted output IDs and card
  payloads regenerated identically, with no restored files or added outputs.
  The overlap proof found zero duplicates with identity `default*` fields or
  scene-table values. The full chain reported zero unexplained parity changes;
  `--check` reproduced 51,927 selections with no errors.
- The Angel wing default safely extended to `showcase` only. `glamour` was
  rejected after 22 output differences and `themes` after 1,084; both remain
  outside Phase 1.

## v3d audit

`v3d_audit.py` runs last and only reads `_analysis`, the scratch tree and
`data\`. It writes `_analysis\audit\index.html`, one page per character
under `_analysis\audit\characters\` and `audit-summary.json`. To support it,
`v3b_reports.py` also writes every delta row to `explained-parity-rows.json`,
and `v3c_scenes.py` writes each converted scene's original JSON and picks
to `v3c-scene-conversions.json`.

The index explains each output delta by cause and shows prompt diffs, the
applied fixes, the misalignment kept for Phase 2 and the rename map. It also
gives every production source file a status with a reason, links and a JSON
diff: kept, edited, merged into `human`, renamed, converted to a table,
shared, removed, added or out of scope. For an edit, the reason names the
parent file that now supplies each removed key, such as an `extends` chain,
folder `_defaults.json`, set `setDefaults`, sex section or item family.

In `_local\evidence\prototype-v3d` (full chain 1,161 s, audit about 20 s), every file has
a specific reason except one, which is flagged for prompt review: the male
`alpha-prime-ordered-crouch.json` drops `eye_neg` and `skin_neg`. The index
is about 19 MB; tables render when opened.

## v3e decisions applied

The December 14 Phase 1 decisions, in the converted tree only. `v3e.py` holds
the tree steps, proofs and reports; `v3d_audit.py` shows them in a "v3e"
section of the same index.

- Named sharing uses `shareWith` (`"self"` = owner only); no converted file
  carries the old `character` key.
- New shared pieces are named by their eventual home `data/art/<rel>`. While
  that file does not exist, the prototype reads
  `out_pipeline\art\<rel>` instead. No converted JSON contains `tmp/` or
  `prototype-v3` (v3d: 58 files).
- Notes are copied verbatim. A note is tokenised only where several
  characters' copies of one shared recipe carry the same text and it names
  no `prompts/` path.
- The Evette/Kris rename is dropped; `female` and `male` keep their names.
- Pose-variant files fold into their primary through `poses` plus `posed`.
  `posed` may now hold a per-pose override (`posed.crouch`, optionally
  sex-sectioned) applied after the shared part. A fold is kept only when a
  full manifest rebuild shows every output id, path, metadata and card
  (including component order) unchanged; a group that differs is reverted
  and listed with its reason.
- Negatives: absent inherits, a plain list replaces, `[]` clears and
  `"{{BASE}}"` splices. Converted piece copies are written to
  `out_pipeline\_v3e\piece-negatives\` and every piece resolves as today.
  The one approved change: the male `alpha-prime-ordered-crouch` drops
  `eye_neg`/`skin_neg` (applied as `posed.crouch.male`, with prompt evidence
  per male). Other cleanup candidates are reported, not applied.
- Propagation proofs touch no character file: a new `_base_sets` recipe, a new
  character (identity plus a one-line `_hero.json`), and a new pose in
  `poses.json`. A single choice (one recipe and pose for one character)
  resolves to the batch's card, prompt and render prefix. The prefix is
  computed against the full declared sibling set of the folder.
- Drift (item 11): pure spelling aliases are normalised in the converted
  tree and recorded in `_analysis\drift-rationalization.json` with count,
  files and prompt effect. Anything that could change meaning or eligibility
  is listed there as a question.

Run the same chain as above with
`$env:ART_PROTOTYPE_SCRATCH = "$PWD\tmp\prototype-v3e"`. Reports:
`v3e-summary.json`, `v3e-pose-folds.json`, `v3e-leaks.json`,
`v3e-notes.json`, `v3e-negatives.json`, `v3e-proofs.json` and
`drift-rationalization.json` in `_analysis`.

Results retained in `_local\evidence\prototype-v3e` (pipeline 1,257 s, `--check` 70 s, audit
34 s):

- Pose-variant files went from 42 to 4 (39 human and 3 Sarazin custom
  before). 38 files folded into 14 primaries, and the first verification
  rebuild matched all 51,927 outputs. Four files remain, each with a
  reason:
  - `alpha-bare-figure-{3qg,3qr,crouch}`: folding would change component
    order (the variant lists `wearing` first). Sampled prompts render
    identically, so this is a candidate if order-only card changes are
    accepted.
  - `alpha-outfit-silk-crouch`: the folder `poses: "all"` default reaches
    this file and expands it into four outputs of its own, which a fold would
    drop.
- The approved negative change reaches 23 males. Ten production files carried
  the overrides; for each, only those two negative lines change, and the
  palette negatives render instead.
- Negatives: 18 pieces now write `"{{BASE}}"`, and all 409 resolve as today.
  Candidates not applied: 11 `[]` lists that appended nothing, 1 piece
  (`grey-even`) that repeats 2 inherited entries, and the male
  `eye_neg`/`skin_neg` overrides that remain on the ordered primary.
- Propagation proofs 7a, 7b and 7c and the single-choice proof hold, with 0
  character files touched:
  - 7a: the new recipe reaches all 46 eligible characters.
  - 7b: the newcomer receives 1,457 workflows with nothing missing.
  - 7c: the new pose reaches 5,566 character-recipe pairs, 78 of them through
    the heels rename.
  - Single choice: the render prefix uses the sibling subsection rule, so it
    differs from a lone render.
- Leaked scratch paths went from 58 files to 0; 4 `data/art` homes are read
  from scratch. Six rewritten archive-path notes became 0.
- Kits (32) and scaffold counts match v3d. Explained parity has 0
  unexplained rows, and `--check` reproduced 51,927 selections.
- Drift: `when.sex` `Female` became `female` in 8 files, with no prompt
  effect because matching is case-insensitive. Ten questions are listed, for
  example inline `pose`/`wearing`/`holding`/`effects`/`camera` text beside
  component slots, `_notes`, generator field aliases, and `Female`/`Male`
  spellings in identity data.

Remaining gaps:

- The three figure poses and silk-crouch stay unfolded.
- Folded primaries list poses explicitly unless the full catalogue applies,
  so they do not gain `-a`.
- The 7b newcomer uses a labelled scratch overlay identity.
- `posed.<pose>` overrides are prototype syntax that the production schema
  and generator do not support yet.

## Outputs to review

All outputs are in `SCRATCH\out_pipeline`:

- `art\` and `animation\` are the proposed source trees.
- `_analysis\report.json` holds the acceptance proofs (`acceptance`),
  parity, coverage, sharing errors and the selected workflows.
- `_analysis\transforms.json` records every standardisation: renames,
  retirements, moves, settlements and generalisations.
- `_analysis\prompt-parity.json` compares the prompts with production:
  identical, content differs, class-settled or moved to test. No production
  workflow may be silently lost (`notSelected` is 0).
- `_analysis\celestial-parity.json` covers the shared celestial pieces
  against the per-character originals.
- `_analysis\naming\summary.json` lists naming changes and removals by
  reason, and must have no unexplained removals.
- `_analysis\drift-inventory\` lists the drifted copies.
- `_analysis\selections\` gives each character's selected workflows, its
  not-applicable videos and its diagnostics by cause.
- `_analysis\diagnostics.json` groups every ERROR, WARNING and info by cause,
  and adds required-trait gaps, vocabulary, slug and orphan checks.
- `_analysis\v3a-proofs.json` holds the goal #1 and rule proofs, each with
  the number of character files it touched.
- `_analysis\v3a-summary.json` is the v3a headline: diagnostics by severity,
  proofs, outfit audience before and after, orphans, the Nizaras slug check,
  rename-map impact and the celestial reduction.
- `_analysis\rename-map.json` lists every rename or move, old path to new
  path, and the identity or hero-piece references each one would break.
- `_analysis\element-variety.json` lists the pieces received per element and
  per character.
- `_analysis\video-scope.json` and `_analysis\outfit-audience.json` cover
  video scope and the per-sex Alpha/outfit counts.
- v3b: `_analysis\v3b-summary.json` is the headline. The detail is in these
  files:
  - `female-tag-preview.json`
  - `bound-renames.json`, including broken references
  - `base-video-retirement.json`
  - `celestial-notes.json`
  - `scene-table.json`: the G16 proof, picks, and the celebration, realm and
    haunt usage
  - `absorption-preview.json`
  - `retirement-checks.json`
  - `explained-parity.json`: by cause vs production and since v3a;
    `unexplained` must be 0
  - `phase2-candidates.json`
- v3c: `_analysis\v3c-summary.json` records fallback behavior, wing-default
  scope, scene-conversion parity and newcomer proof; `v3c-scene-pick-overlaps.json`
  records identity-default and scene-table overlap checks.
- v3d: `_analysis\audit\index.html` is the human review page; start with
  Overview, Fixes and File review.

## Known debt

- `pipeline_model.py` is about 79 KB. It mixes discovery, resolution,
  standardisation, proofs and analysis. Split it into cohesive modules before
  any of it becomes tooling.
- The chain depends on the v1 helpers (`model`, `items`, `later_model`,
  `traits_model`) and their scratch outputs. Tooling should resolve the new
  source tree directly instead.
- The standardisation steps are one-time migration logic, not generator
  behaviour. Keep that separation when the logic moves to tooling.
- The `_kits` and the scaffolders were retired on December 23, 2026. The
  kit and scaffold checks (`e2e.py`, `v3b_retire.py`, `v3b_decisions.py`,
  `v3b_scenes.py`, `v3e.py`) predate that: they now find no kits, and
  `v3b_scenes.py` fails reading `scaffold_angel_library.py`. Check out a
  commit before the retirement to rerun them.
- Since BS5a most set cards are thin `extends` cards. `later_model.py`
  resolves them through `tools/generators/base_sets.py`, but
  `traits_model.py` still fails its early parity check on recipes that
  differ by sex (December 31; see the plan's BS1e checkpoint).
