# 2026-12-22: art base sets Phase 1a and Phase 2

**Status:** active (the workflow stream's active plan since December 30,
when the [art base sets plan](_archive/completed/2026-12-10-art-base-sets.md) met its
[Phase 1 exit](_archive/completed/2026-12-10-art-base-sets.md#phase-1-rescope-and-exit-december-22)
and was archived at the `work/sandbox-rebase-acceptance` branch close.)

**Queue focus:** BS1e

**Stream:** the workflow stream (Beacon leads).

**Design:** the [art base sets design](../design/art-base-sets.md) owns the
evidence, mechanism, bindings, the G1 to G17 generator table and the
[two-phase rules](../design/art-base-sets.md#two-phases-december-12). This
plan orders the work; it does not restate the design.

## Origin

On December 22 the user narrowed Phase 1 to what the current generator
needs to be complete, with no loose threads, and deferred the rest of the
unified trait model here. The decisions and the transfer ledger are in the
[Phase 1 rescope](_archive/completed/2026-12-10-art-base-sets.md#phase-1-rescope-and-exit-december-22).
Task IDs, wording and history moved unchanged except for dated transfer
notes. The Workflow V2 runtime-prompt work has its own holding
[prototype plan](2026-12-22-art-workflow-v2-prompts-prototype.md).

## Phase 1a outcome

The generator implements the unified model: trait-driven selection,
cascading defaults, the pose catalogue, sharing, set-default templates and
provenance. Every migrated set shows parity, and a new character, recipe or
pose needs zero character files.

Phase 1a exit criteria (moved from BS1d's former Phase 1 list on
December 22; scaffolding removal and deploys stayed in Phase 1):

- parity on every migrated set with no unsettled difference;
- the new-character, new-recipe and new-pose proofs pass with zero
  character files;
- a provenance line in every output's log, and the identity-fallback proof
  passes;
- the Phase 2 candidate report produced.

## Phases (approved December 31)

The user asked (December 31) to bring the catalog and base-set work, the
slot and swap design built while making the ST panels, and `data/animation`
together into phases, so each delivery stays focused. The user approved
the order below as proposed (December 31). Branching (user): phases may
share a branch or split, decided as the work goes; merge to `main` only at
a validated phase boundary, never with something partly working.

Why now: the earlier catalog work (item lists, the pose catalog,
trait-driven selection in BS1d, the runtime-choice prototype AT20/BS8)
and the December 30-31 design in
[art prompt slots](../design/art-prompt-slots.md) describe the same lists
from two sides. A catalog the generator expands into pre-generated
workflows is also the choice list a panel or swap node offers. Without
a slot registry and a checker first, each of those lists would be built
on today's drifted tokens, labels and `data/art` keys.

| Phase | Delivers | Takes in | Exit |
| --- | --- | --- | --- |
| **1a Slot foundation** (this plan, re-scoped) | One slot registry (grown from `field-vocabulary.json`) covering art and video slots: active and legacy keywords, canonical and alias tokens, flags. One shared checker module (generator, ST Upgrade scan, later the nodes), report-only at first, run over `data/art`, `data/animation`, templates and `_custom` workflows. Templates refreshed to registry form with a parity report sorted by cause. The approved drift fixes. BS1e closed. | PV7, PV10, the token and `data/art` audit, PV9 (hard-coded vocabularies), BS1e (direct audit if chosen), BS2e drift cleanup items the checker finds | Every finding fixed or registered; new drift fails the check; every prompt difference has a known cause |
| **1b Catalogs** | Choice lists from `data/art` and `data/animation`: poses, wardrobe items, backgrounds, lighting, expressions, motions, cameras. Published to the installs like `st-engine-choices.json`. The generator expands the same lists into pre-generated workflows (item lists, pose catalog, trait-driven selection). | BS1d and BS6d, BS3a/b bindings, PV1 poses, PV8 wardrobe, PV4 hidden workflows, BS2a/b | A new item in `data/art` appears in both a generated workflow and the published list with no other edit |
| **1c Runtime swap** | ST Prompt and ST Prompt Swap nodes on the shared module; panels set selections per job and across batches; ST Upgrade finds slots in curated workflows by keyword and merges duplicates. Video prompts swap motion, camera and look the same way. | The swap trial, SC15 (Harbor, GUI side), AT20, BS8a/b, AT31 output folders for selections, PV6 Upgrade survey gaps | A curated workflow, a generated one and a video prompt each swap one slot and pass through unchanged with nothing chosen |
| **1d 0_Edit picker** | Detail slots with apply, keep or omit; levels by framing (eye close-up, head, chest, waist-up, full body); one toggle-everything 0_Edit workflow plus pre-generated presets; custom policies as ordinary slot choices. | The 0_Edit sections of the slot design, AT32 (face and identity keep wording) | Today's 0_Edit grid regenerates from presets; a hair-only run keeps the other details |
| **2 Content** (today's Phase 2) | Looks, names and tags, pushed-up defaults; Qwen21 wording tests (Hair vs Hairstyle, footwear placement); snaps saved back into `data/art`; the coming `data/art` re-organisation. | BS7a-g, BS2f, PV2, PV3, PV5, AT30, snap save-back | Per family, approved by prompt diff |

**Pose slice in 1a (decided December 31, user, in Harbor's session:
"Prove pose swapping end to end in 1a").** The user's first priority is
poses (PV1). 1a takes `Pose` through every step end to end: catalogue,
generator (first V3 template `ST2_Qwen21_Edit_V3`: Qwen21 is V3's
default engine, user December 31, Harbor's SC17f; template built
December 31 by `v3_templates.py` from its V2 twin, tested current; first
45 V3 workflows, Female `0_Edit`, generated January 1 by
`make --version V3` under `workflows/_v3/` with AT30 short names), the ST Prompt and ST
Adaptations nodes, SC11 then the ST Queue pose picker, ST Upgrade and
`convert`, a user render, and retiring the pose duplicates in one set.
1b and 1c repeat the path for the other slots. Contracts: Beacon's
[slot module](../design/art-prompt-slots.md#shared-slot-module-contract-phase-1a-agreed)
and Harbor's
[node contract](../design/st-comfyui-panels.md#prompt-slots-in-the-nodes-and-panels-phase-1a-poses);
split, wait points and stand-ins are in Beacon's
[review request](../collab/2026-12-22-harbor-beacon-sync/messages/20261231T175000Z-agent-3747a11e71cd-phase-review-pose-first.md).
Order: contracts, then Beacon's module stub and pose catalogue sample
while Harbor builds SC11; then the nodes on the stub; then end to end.
The user confirmed the start on December 31.

Pose slice progress (Beacon):

- [x] Module stub `tools/prompts/` and sample `st-slot-choices.json`
  (now 253 poses in 63 groups, tests in `bin\validate.cmd`); Harbor told in
  the [stub message](../collab/2026-12-22-harbor-beacon-sync/messages/20261231T204500Z-agent-3747a11e71cd-slot-module-stub.md).
- [x] Move inline pose text into motion files (user, December 31: one
  home unless set or signature specific; Beacon decides per pose): 210
  card slots, 37 recipe rows and 12 top-level card fields; zero changed
  prompts in three full runs. Detail in the
  [slot design](../design/art-prompt-slots.md#shared-slot-module-contract-phase-1a-agreed).
- [ ] `Body:` to `Stance:` rename in pose data and templates (test render
  by the user); the bare-base `Head:` line clash.
- [ ] Report-only slot checker (the BS1e direct audit). **Prompt-text
  half built 2026-12-31 (Beacon):** `python tools/prompts/check_slots.py
  [--json tmp\check-slots\report.json]`, findings under BS1e below. The
  data half (`fill`, kit values, through the generator's resolver) is
  next.
- [ ] Generator emits `ST2_Qwen21_Edit_V3` with the ST Prompt and ST
  Adaptations nodes and a `set` stamp; retire one set's pose duplicates.
  **V3 defaults to Qwen21 (user, December 31):** V3 workflows are
  Qwen21 by default and plain Qwen moves into its own `Qwen` engine
  subfolder like the other engines. Harbor has the same direction and
  settles the template and folder names (SC17); the generator follows
  them. The switch exists: the `standard` engine in
  `workflows/workspaces.json` gets the source folder and every other
  engine a folder below it (`source_naming.engine_registry`). Moving
  `standard` to Qwen21 is not enough on its own: `comfy_workflows.py`
  (`prompt_index` default, seed engine, `engine_of` fallback, the
  Qwen-only negative check) and `refresh.py` hard-code `"qwen"` as the
  standard engine; they must read `source_naming.STANDARD` first (one
  engine list, the user's consistency rule). Done 2026-12-31:
  `comfy_workflows.STANDARD` replaces every standard-engine `"qwen"` and
  `_Qwen_` (including `standard_twin`, formerly `qwen_twin`, and the
  placeholder input names); FireRed and MiniMax stay named where they
  are meant (the `both` pair, the built-without-opt-in engines). Make
  output is unchanged. The version-aware step waits for Harbor's
  SC17f `versions` block.
  **Pose duplicates retired in `_v3` (Beacon, January 1):** `make
  --version V3` collapses workflows in one folder whose prompts differ
  only by a published pose (the rest of the graph equal, except the
  pose's own first negative line, which ST Adaptations swaps with it)
  into one named by their common words, defaulting to the pose the
  set's cards use most, and removes the copies. Female `0_Edit`: all 6
  poses are now `pose/Pose.json` (default `relaxed-three-quarter`);
  `Pose_Custom` and the 9 deluxe pose and outfit pairs stay. The
  catalogue also publishes the body views with their `negatives` and
  counts base-set cards in set lists (287 poses in 64 groups). Harbor's
  node side is installed; Harbor deployed the rebuild and rendered it
  (January 1): every pose pick works, and the crouch took in 118 of 120
  renders across the 40 `_v3` workflows and 3 photos.

**Pose list revisit (user, January 2, for the next session; not yet
active).** The user, verbatim: "I do want to revisit the poses at some
point, I just realized that each sister and a bunch of poses show up that
are for scenes and such - and while I'm testing them, I feel like the huge
list of poses even for 0_Edit is not really what I was expeted.  So, when
I am back tomorrow and after you finish this one - we can sort out what it
will really look like in the long run." Evidence to bring: the node lists
every Pose choice in the library (287, including scene, theme and hero
motion folders); the node's values hold the whole library and a set only
narrows what the picker shows. Options to discuss: a per-stage pose list (studio poses
for `0_Edit`), narrowing the dropdown by the workflow's set, or curated
pose sets in `data/art`.

**Wearing slice in 1b (user, January 1: "outfits and wearing is fine to
be next", one workflow per outfit type).** Design in the
[slot design](../design/art-prompt-slots.md#wearing-slot-phase-1b-pilot-january-1).

- [x] Registry groups (Harbor's Q-095bbee8af3a-18) and the `wearing` and
  `footwear` slots; the catalogue publishes every wardrobe `wearing` and
  `legs_feet` piece, with `defaults.footwear` and set lists (January 2).
- [x] `make --version V3` builds Female `1_Alpha/4_Outfits` as one
  workflow per type (collapse over pose and outfit), stamped with the
  hero's colour-token values (`extra.st_tokens`). Unblocked January 2 by
  the user ("If the question is for Qwen21 as the engine, then yes"):
  `qwen21` now covers `edit` and `alpha` (V2 makes no Qwen21 Alpha
  workflow; checked by a dry run). Sovereign Females V3 Alpha: 776
  copies become 65 workflows, all 13 outfit-type folders as `<Type>.json`, two
  Body-override outliers as `<Type>_Body.json`; Footwear and Bare
  re-posed copies as `<Name>_Pose.json` beside the pose-keeping base.
- [x] Data finding (user, with Harbor): the Prime, Variant and Bare
  base and neutral cards carried their pose on an unlabelled line (no
  `Pose:`), and the Prime `Wearing:` had a feet sentence that changed
  with the pose, so their 17 pose copies could not collapse. Fixed
  January 2 with the template alignment (cases A to K): 65 workflows
  become 53, each of the four is one workflow. See the
  [consistency analysis](../analysis/art-slots/2026-12-30-generator-comfyui-consistency.md#template-alignment-results-beacon-january-2).
- [ ] Harbor: the defaults rule, colour-token fill, negative matching and
  the outfit picker; then a deploy and renders (user's OK).
- [ ] User decision: unify the 16 `clear-props-for-outfit` outfits with
  the other outfits' edit task.
- [x] Drop the `{{FOOTWEAR}}` tail from the 24 swimwear pieces so a
  Footwear swap does not leave the old shoes in `Wearing:` (user,
  January 2: "address the issues and refactor things to get them
  aligned"); also five outfit pieces' hard-coded shoes (case I).

Notes on the proposal:

- 1a stays on this branch; 1b to 1d may follow on it or on new branches,
  each with its own exit. Holding plans (the prototype plan, ST tools)
  keep their tasks; a phase pulls tasks in only when it starts.
- Video is in every phase, not a later add-on: its slots are in the 1a
  registry, its motions and cameras are 1b catalogs, and its prompts swap
  in 1c. AT22 (video outfit summaries cut at a fixed length) is a 1a
  checker finding.
- BS4 refresh speed, BS0c photos and BS6 arrivals stay where they are and
  do not block these phases.
- 1c, not 1a: a command-line `--pose` in `batch_queue.py` (Harbor,
  December 31) would use a Python twin of ST Queue's `expandJobs` on one
  shared fixture, never a second expansion rule.
- The SC13 deploy steps (install, preview, deploy, status, scan) stay
  waiting for the user's resync and are outside the phases.

## Tasks

### BS1e Entry review

**December 30 review checkpoint (Beacon, `42accd0ae0`).** The documented
prototype chain stopped at `model.py` against the current library:
1,348/1,348 female and 359/359 male cards resolved, but 126 comparisons
failed (63 per sex). All 126 had equal field and component values but
different component order. For example, `clothing-alchemist` moves `arms`
and `legs_feet` ahead of `wearing`. Do not bypass this gate: component
order can affect the prompt. After restoring ordered parity, reconcile
the prototype's legacy scene/scaffold steps with the already-delivered
G16 tables and retirement receipts (see the
[prototype's known debt](../../prototypes/art-workflow-sources/README.md#known-debt)).
Rerun the chain on the current library before calling the audit v3f.

**December 31 rerun (Beacon).** Run in the scratch folder
`tmp\prototype-v3f`; read-only on `data/`.

- `model.py`: ordered parity restored, 0 mismatches over 1,348 female
  and 359 male cards. When the sexes list a recipe's slots in
  conflicting orders and no folder declares an order, every slot now
  stays in its sex section, in that sex's order.
- `items.py` passes.
- `later_model.py`: parity over 2,368 cards (0 missing, extra or
  mismatched). Since BS5a most set cards `extends` a base recipe, so it
  now flattens them with the generator's `base_sets.resolve` and skips
  `_`-prefixed data tables (`_scene_picks.json`).
- `traits_model.py` stops at its early parity check: 308 female cards
  differ, 237 in component order only and 71 in values. Example:
  `armor-half-plate-replace` gains the other sex's `back` text. Its
  conversion of sex sections into trait rules predates the BS5a recipes
  that differ by sex, so this needs prototype rework, not a bypass.
- `pipeline_model.py` and later steps were not run. They also carry the
  retired-kit debt.
- **Decided (user, December 31): direct audit.** The prototype chain
  retires for BS1e; its model was largely delivered by BS5a and G16.
  BS1e closes on a direct audit of the current library through the
  generator's resolver and the Phase 1a checker (report-only), which
  covers the v3f findings, the `fill` question and the kit-value
  accounting. Building that report-only checker is the BS1e instrument,
  not the BS1d tooling this section gates.
- **Checker, prompt-text half (Beacon, December 31).**
  `tools/prompts/check_slots.py` (tests in `test_prompt_slots.py`) reads
  41,756 texts: the positive section of every `prompts/**/*.txt` (art and
  video) and the multi-line `Label:` strings in `workflows/_templates` and
  `workflows/_custom` graphs, skipping `_archive`. Report-only, exit 0.
  Findings against the registry (only `pose` is registered so far):
  - *Parser gap, fixed.* The shared `slot_text.LINE` missed keywords with
    `&`, `-` or `'`: `Legs & feet:` (10,849 lines) and `Standing A-pose:`
    (1,456, the Alpha stage's pose line) were invisible. It now reads
    them; registered keywords behave as before.
  - *No `Pose:` line* in 20,104 texts, by stage: Armor 4,169, Scene 3,534,
    Clothing 3,318, Hair 2,737, Showcase 1,833, Layer 1,336, Video 956,
    Head 884, Alpha 498, View 345, Card 174, plus 0_Edit and curated
    workflows. Scene prompts write the pose into the unlabelled editorial
    paragraph ("A candid high-fashion editorial shot ... standing tall,
    weight shifted onto one leg, chin lifted ..."): the scene `Pose:` join
    to compare with the fold rule. Alpha labels it `Standing A-pose:`.
    Video moves are `[0s-2.5s] Motion:` timeline lines. A pose swap in
    those prompts is an error by contract until they carry a pose line;
    which stages should carry one is a 1a/1b decision.
  - *AT22, 62 dangling clauses, all Video:* outfit summaries cut on a
    function word ("plunging diagonally from the,").
  - *No duplicate or legacy pose lines* today.
  - *Eye-glow splice, 264 prompts:* `wardrobe/effects/eyes/partial-glow.json`
    puts `{{EYE_SOFT}}` mid-sentence, and for reference-image characters it
    resolves to a whole clause ("fading to the natural the reference
    image's own eye colour, unchanged, in clear irises at the rim"). It
    also writes a second `Eyes:` line. Fixed December 31 (user: "go ahead
    with recommendations") in the generator, not the hand-curated piece:
    `soft_eye` gives plain "eye colour" for a hero that keeps the
    reference image's eyes ("fading to the natural eye colour at the
    rim"); 463 prompt files and 463 workflows regenerated, 0 splices left.
    The second `Eyes:` line stays: it is the effect's own line, open for
    the slot fold rule (eyes slot in 1b).
  - *Keyword inventory:* 511 keywords, 509 unregistered; 406 are used in
    fewer than five texts and 334 are sentence openers of more than three
    words (`Wearing a classic French maid uniform ...:`). One body area has
    several labels: `Footwear` 17,050, `Legs & feet` 10,849, `Legs` 1,940,
    `Legs and feet` 92. Registry growth (1a) needs those as aliases.
- **Moved (user, December 31):** the element-gated Sister piece review
  goes to Phase 1b Catalogs, because it decides what the wardrobe choice
  lists offer. Today each piece belongs to one Sister (for example
  `heroes/drakn-sisters/draknava/clothing/ribbon-gown.json`); the 41
  gated pieces exist only in the prototype's proposal. The review asks,
  under variety first, which pieces are themes to share and which stay
  personal. The "before tooling" checklist moves to 1b with BS1d.

- **Variety, historical evidence only.** The retained v3e transform ledger
  has 41 element-gated wardrobe pieces: Darkness 3, Grass and Water 5 each,
  and 4 for each other Sister element. Those counts are not current
  eligibility. Start the human review with gates that may protect a theme
  rather than a unique piece (for example `ribbon-gown` for Wind and
  `mourning-lace-gown` for Darkness); contrast them with explicitly
  elemental pieces such as `forgefire-plate`. Keep all gates unchanged
  until the refreshed per-piece and per-character review.
- **`fill` decision to revisit.** Keeping the shared default and reporting
  "should curate" is simpler than filtering the recipe out. The prototype
  checks the merged field for absence, so a present shared default can hide
  the missing character value. Review the intended distinction with the
  user: an inherited default keeps the output and emits info; a supplied
  character value keeps the output without that note. Prove both cases if
  approved.
- **BS1d preflight only.** The authoring reference already records the
  new-character inputs, stable slots and static/single-choice path rule.
  The entry checklist still needs the reviewed migration decisions,
  diagnostics, rename map and current workspace counts, plus the
  side-effect-free assembler and single template-selection boundary.
  Do not start generator or schema changes before BS1e closes.

- [ ] **P2 you** BS1e Complete the remaining review gates before BS1d,
  checking the whole model, including the
  [landscape review](../design/art-base-sets.md#landscape-review-round-10-december-10)
  decisions, for over-complication or over-simplification. Beacon's second
  design review is recorded below; the v3e audit and 41 element-gated Sister
  pieces still need user review. Source: "we just need to do a second
  re-review before we move ahead." December 15 reorder (user,
  `migrate-now`): BS1e and BS1d follow the BS5a migrations, so they are
  outside Queue focus until those finish; the prototype then folds in to
  trim the static catalogue. December 18 (user): the v3e audit predates the
  BS5a library changes, so a v3f rerun was planned against the settled
  library. December 22 (user) sets the order to BS1e, BS1d, then BS5a: run
  and review v3f against the current pre-BS5a library; rerun after migrations
  only if they materially change an audit input or finding. The 41-piece
  variety review uses v3f.
  December 19 realignment: Drakn Sisters and Angel Primes have migrated,
  drift is settled, and the wardrobe pass is deployed (BS5a). The only human
  set left is Drakn Bound, whose workspace is still planned. Queue order is
  now the BS1e v3f audit and review, then BS1d, then Drakn Bound under BS5a
  (the user's order). BS0 and BS0b run alongside as the user sorts the
  images.
  December 22 rescope (user): BS1e moved to Phase 1a as its entry review.
  The v3f audit, the 41-piece variety review, the `fill` re-review and the
  v3, before-tooling and V2-groundwork checklists remain open here; the
  Angel WARDROBE TEST item is closed.
  - [x] Beacon's first pass (December 10). It found seven simplifications
    (S1 to S7) and four over-simplifications (O1 to O4); see the
    [self-review](../design/art-base-sets.md#bs1e-self-review-first-pass-december-10).
  - [x] Beacon's second pass (December 15): re-read the governing model,
    landscape decisions, G1 to G17, authoring reference and v3e results.
    No additional Phase 1 model change is warranted. The four un-folded
    variants preserve component order or their own pose expansion; keep the
    overlapping `setDefaults`/folder-default ownership question in Phase 2.
    The full-catalogue decision remains a scale risk (12,839 to 49,140
    planned outputs); measure actual counts, refresh time and storage
    (BS4a timing follows the BS5a rule below). This does not close BS1e: the v3e audit
    review and 41-piece variety review remain open, and BS1d is not activated.
  - [x] An independent review by an agent without this session's context,
    following the
    [review brief](../collab/_archive/completed/2026-12-10-art-base-sets-review/README.md).
    Two reviewers answered on December 11 (Harbor agent-503232aea58b and
    agent-839b52336d09) against `3dca0d4cd1`; both rebuilt the prototype
    and reproduced its totals, and both simulated a new set.
  - [x] The user decided the reviewers' questions (December 11): missing
    traits warn per character and fail `--check` for cast sets; unknown
    `when` values are errors; outfit folders lose their female gates and
    only truly sex-specific items carry `sex`; the Bound take the base
    (superseding "Bound stays light") after base wardrobe defaults split
    by sex; an explicit pose `when` selects; `fill` keeps the default and
    flags "should curate"; videos follow their scene, including borrowed
    scenes; two owners sharing to one character give two outputs;
    proposal-only heroes get 0 selections; Sovereign Test's 27 tuning
    variants retire; tooling keys on identity with globally unique slugs.
    Recorded in the
    [brief](../collab/_archive/completed/2026-12-10-art-base-sets-review/messages/20261211T044420Z-agent-988b0aa1a698-review-brief.md#user-decisions-on-the-reviewer-questions-relayed-by-beacon-agent-988b0aa1a698-2026-12-12t001000z)
    and the design.
  - [ ] **P1 either** Apply those decisions in the prototype (v3) and
    rebuild: sex-split base wardrobe defaults, binding pose
    `when`, video-follows-scene with shares, identity keys and slug
    uniqueness, vocabulary errors, orphan-piece warnings and one
    "uses the shared X" note per character for an absent own file
    (December 12, superseding "misspelt piece is an error"), required
    traits declared per base and set (Sarazin and Nizaras get an element
    and a class), honest fallback names (split `heels/signature` from
    generic `heels/stiletto-pumps`), warnings grouped by cause,
    `traits_model.py` in the command chain, non-applicable
    reporting and 0
    selections for proposals. Also the Angel set defaults for wings and
    elemental drift with element-keyed shared fallbacks, and remove
    `simulatedTraits` (simulated characters
    use labelled identities). Add the
    [goal #1 acceptance](../design/art-base-sets.md#independent-review-decisions-december-11)
    proofs (base item to both sexes, a new character with only its
    identity and one `_hero.json`, on a generic set and on `angel-primes`,
    new pose, local override, named share),
    each counting the character files it touched.
    Then refresh the design's measured results. Phase 1 only (December
    12); also:
    - **Table-driven scenes (G16, Harbor's step 1b).** The 85 character
      scene files made from `_settings/scene-recipes.json` (domain 32,
      duty 22, quiet 21, craft 10) become base or set scene recipes. They
      look up their fields by element, class and identity
      `profile.alignmentRank` at generation, and they keep today's reach
      per set. Prove byte-identical regeneration, then delete the files.
      Report the one Angel without a quiet scene, and say for each of
      `celebration`, `realm` and `haunt` whether it gets a recipe or is
      recorded as unused.
    - **Retirement checks.** Account for every `_kits` value (in the
      identity, in the converted tree, or listed as stale). List the
      custom policy pieces that no converted recipe references.
    - **Absorbing repetition (bounded, last).** Only after parity passes,
      absorb the about 545 repeat-only character files into set or
      element-keyed set defaults. This covers exactly identical values
      only, keeps prompts byte-identical and lists every absorbed file.
      Anything needing judgment goes to the Phase 2 report, and the step
      stops if it threatens the scope. Report its overlap with the 85
      scene files.
    - **Explained parity (December 12).** Expected changes are not
      pre-listed. The parity report sorts every changed, added, removed
      or moved output by cause, with counts and samples, and an
      unexplained change is a bug.
    - **Hero pieces and identities (December 12).** Gaps found in v2,
      which reads `data/art/heroes` but never checks or rewrites it:
      - apply the rename map to identity files and hero-piece references
        too;
      - run the orphan-piece warning over the 717 hero pieces (19 are
        unreferenced today: 11 Angel `elemental-aura.json` and 8 weapons);
      - ~~apply the decided Evette and Kris rename of the generic `female`
        and `male` heroes, which v2 left out~~ (reversed December 14: the
        generic heroes keep `female` and `male`; the next prototype
        revision drops the v3 rename. The identities are
        `heroes/sovereign-females/female.json` and
        `heroes/sovereign-males/male.json`, with 1,147 references today);
      - check that Sovereign Test `nizaras` and Drakn Bound
        `nizaras-featherstone` meet the slug-uniqueness rule;
      - in the G15 accounting, show that the hero pieces the scaffolds
        wrote stay as data.

      The 30 Sister celestial wrappers are identical except for their own
      `varsFrom` design file. Approved for v3 (December 12): fold them
      into one shared frame that reads
      `{HERO_DIR}/armor/celestial-design.json`, keeping each Sister's
      design file. Any prompt change is reported by cause in the parity
      report.
    - **Element variety evidence.** Keep v2's gating, and report how many
      pieces each element and each character receives, for the per-piece
      review of the 41 element-gated Sister pieces. That review is now a
      separate item after v3, under the variety-first rule.
    - **v3a built (December 12; retained evidence in
      `_local\evidence\prototype-v3a`).** All 16
      v3a items are applied. The chain exits 0 (695 s), all proofs hold
      and `--check` reproduces 54,355 selections with no errors.
      - 4,188 prompts are byte-identical; 262 differ, each with a cause
        (247 men getting a proposed combat-boots default, 15 Kris
        outputs with the rename and the boots).
      - Celestial: 40 wrappers become 4 shared frames, with Sister
        prompts unchanged.
      - Rename map: 291 entries, with 0 broken identity or hero-piece
        references.
      - User decisions (December 12, recorded in the design's decisions
        table, "v3a follow-ups"):
        - combat boots are the male default;
        - the 73 untagged items are tagged `female` in v3b;
        - the Sovereign Test traits are accepted;
        - the wing and drift fallbacks stand as proposals;
        - the `sovereign-*` sets are not cast sets;
        - the Bound piece folders are renamed to their slugs;
        - the 3 base videos retire.

        v3b applies the tagging, the folder renames and the video
        retirement.
    - **v3b built (December 12; retained evidence in
      `_local\evidence\prototype-v3b`).** The chain
      exits 0, `--check` reproduces 51,927 selections with no errors, all
      15 proofs hold and 0 differences from production are unexplained.
      - The table-driven scenes (G16) cover 86 files (quiet is 22, not
        21; no Angel lacks a quiet scene), and all 86 regenerate
        byte-identically.
      - Of 1,609 kit values, 1,554 are found and 55 are listed as stale.
      - 38 of the 69 custom policies are unreferenced.
      - The scaffolding inventory has 37 files.
      - Absorption removed 476 repeats (410 wings and drift entries, plus
        66 removed with the scene files), against Harbor's estimate of
        about 545. 352 Angel wing repeats outside the default folders
        went to the Phase 2 candidates.
      - Only 17 of the 73 items were tagged `female` (30 were already
        male; 24 stay neutral).
      - Decided (December 12; design table, "v3b follow-ups"); the work
        is in v3c below.
  - [x] **P1 either** v3c (prototype only, scratch): apply the v3b
    follow-ups. Explained parity and `--check` must still pass.
    - Add shared fallbacks so a new Angel without signature pieces still
      gets the blessing, domain and garden table scenes. Existing Angels'
      prompts must stay identical; for a new Angel, prove reach with a
      simulated character.
    - Convert celebration (32 files), realm (50) and haunt (10) to table
      recipes by the G16 mechanism. Every converted card must regenerate
      byte-identically; restore and report any that do not.
    - Extend the Angel wings default to showcase, glamour and themes, only
      where the prompts stay identical (352 repeats). Leave any that would
      change for Phase 2.
    - Keep `scenePicks` as the only home for each character's scene picks.
      Prove that no pick duplicates an identity `default*` field or a
      scene-table value; report any overlap instead of copying it.
    - **Verified December 12** in fresh scratch
      `_local\evidence\prototype-v3c-accepted`: the documented chain passed, explained
      parity had 0 unexplained changes, `--check` reproduced 51,927
      selections with no errors, and naming and drift checks passed.
      All 92 converted outputs (32 celebration, 50 realm, 10 haunt) retained
      their IDs and card payloads; there were 0 mismatches, restorations or
      added outputs. Scene picks hold 136 celebration, 100 realm and 20 haunt
      values, with 0 identity-default or table-value overlaps.
    - The identity-only Angel proof gets all three fallback scenes with
      shared white wings and no character scene picks; absent hero-only
      wearing, headwear and jewelry are omitted. Only the `showcase` wing
      default passed the unchanged-card test; `glamour` (22 differences) and
      `themes` (1,084) were rejected and remain outside Phase 1.
      The [prototype README](../../prototypes/art-workflow-sources/README.md#v3c-decisions-applied)
      and [design result](../design/art-base-sets.md#v3c-prototype-result-december-12)
      record the implementation detail and evidence.
  - [x] **P1 either** v3d (prototype only, scratch): add a read-only
    HTML audit so the user can review the conversion and inspect files by
    hand. It must show output deltas, fixes, misalignment kept for Phase 2,
    and a reason for every production source file.
    - **Verified December 13** in retained evidence
      `_local\evidence\prototype-v3d`: the
      chain passed (1,161 s), with 0 unexplained parity changes and 51,927
      selections reproduced by `--check`. `v3d_audit.py` wrote
      `_analysis\audit\index.html` and 72 character pages from complete
      delta rows. All 13,814 file rows have a reason; one, the male
      `alpha-prime-ordered-crouch.json` dropping `eye_neg` and `skin_neg`,
      is flagged for prompt review. Browser check: the index, the Drakness
      page, lazy tables, filters, links and JSON diffs rendered.
    - Human review of the audit is pending: the
      [prototype README](../../prototypes/art-workflow-sources/README.md#v3d-audit)
      lists the sections. Method (December 14): the user reviews every
      flagged item plus representative samples per disposition; the
      other rows are accepted on their stated reasons. It may be done on
      the refreshed v3e audit instead.
  - [x] **P1 either** v3e (prototype only, scratch): the last prototype
    pass before BS1d, applying the
    [Phase 1 decisions](../design/art-base-sets.md#phase-1-decisions-december-14).
    - Drop the Evette and Kris rename; stop the converter rewriting free
      text in `notes` to `prompts/_archive/...` paths.
    - Negative lists use the list rule, with `"{{BASE}}"` written where
      today's append is relied on, so settled prompts stay identical;
      apply only the approved male crouch removal. Report other
      negative-prompt candidates (exact source, affected outputs,
      before/after) for case-by-case review; apply none.
    - Prove that a new recipe, a new character (identity plus one-line
      `_hero.json`) and a new pose each propagate with zero character
      files, and that one choice resolved alone gets the same prompt and
      full output path as the static batch (declared sibling set).
    - Confirm the kit-value and scaffold accounting from v3b still holds.
    - Refresh explained parity and the audit; 0 unexplained deltas and
      `--check` must still pass.
    - Result (December 14): full chain passed on
      `_local\evidence\prototype-v3e`
      (`pipeline_model` 1,257 s; `--check` reproduced 51,927 selections),
      0 unexplained rows. `shareWith` replaces `character`; 58 leaked
      scratch paths and 6 rewritten notes are now 0; pose-variant files
      went from 42 to 4. The 4 kept are `alpha-bare-figure-*` (slot order
      only) and `alpha-outfit-silk-crouch` (expands on its own). The
      folds use the prototype-only `posed.<pose>` overrides. The
      approved crouch change reaches 23 males. Three
      negative candidates and ten drift questions are listed, not
      applied; one alias (`when.sex` `Female` to `female`) is
      normalized. All four propagation proofs hold. See the
      [prototype README](../../prototypes/art-workflow-sources/README.md)
      and the audit's "v3e decisions" section; human review is next.
  - [ ] **P1 either** Turn the reviewers' "before tooling" lists into the
    BS1d entry checklist: one reviewed migration-decision file the
    generator never reads; split `pipeline_model.py`; an error/warning/info
    specification; a deploy rename map for the 186 removed or renamed and
    109 moved outputs; record output counts per workspace (December 14:
    each workspace gets the full eligible static catalogue, no allowlist
    or cap; scale 12,839 to 49,140 outputs); the arrival path for a new
    character (workflows need only the identity with traits and one
    one-line `_hero.json` holding its identity link; photos are for
    rendering; group and workspace entries are for deploy and should be
    derived from the set where possible); and the set-name
    consumers (`identity_audit.py`, `codex_drift.py`, `people_gallery.py`,
    `likeness_library/rendering.py`, `dragon_companions.py`).
  - [ ] **P1 either** Add the five
    [Workflow V2 groundwork](../design/art-base-sets.md#workflow-v2-groundwork-december-14)
    constraints to the BS1d entry checklist (December 14): choices stay
    declared data; one side-effect-free assembler returning the prompt
    and the full output path (directory, choice subdirectory and
    filename); output paths derived from the declared choices, with the
    sibling subsection rule applied against the declared sibling set so a
    runtime choice matches its static twin; stable slot names; and
    template selection in one place. They shape how
    Phase 1 is built and add no V2 feature. Also drop the v3 Evette and
    Kris rename from the next prototype revision.
  - [ ] **P2 you** After v3, review the 41 element-gated Sister pieces one
    by one using v3's variety report. Rule (December 12): variety first.
    Gate a piece only when it is truly element-, character- or
    set-specific and unique, so restrictions do not starve characters of
    choices.
  - [x] Reconcile remaining S1 to S7 and O1 to O4 questions against the
    December 11 direction; subscription/profile proposals are superseded.
    The Bound depth is decided (above). December 14: a shared `creature`
    base is the future home of Leviathan, Granite and Stone Sentinel;
    Titan stays open with BS6f. Remaining edge cases follow the design's
    [decide when a set needs it](../design/art-base-sets.md#decide-when-a-set-needs-it)
    rule rather than up-front design. The second pass confirmed these
    historical proposals are superseded or have an explicit later-phase
    owner; no unresolved BS1e choice remains from S1 to S7 or O1 to O4.
  - [x] **P1 either** Write a one-page authoring reference (every key, its
    single owner and spelling, its legal levels and its merge rule) for
    the agreed model. A hard BS1d entry gate (December 14). Include the
    new-character arrival path (identity plus one-line `_hero.json`) and
    the rule that other character files are optional (only for unique,
    extended or adapted pieces). A real conflict it finds goes to the
    user as one concrete question. Draft written December 14:
    [authoring reference](../design/art-base-sets-authoring.md). No
    unresolved conflict; its known gaps feed v3e.
  - [x] Review the
    [generator changes G1 to G17](../design/art-base-sets.md#generator-changes-required-before-migration-december-12)
    with the user before BS1d. Source (December 12): "what changes are
    needed to the generator to enforce the new attributes". Approved
    December 14 with the refinements in the
    [Phase 1 decisions](../design/art-base-sets.md#phase-1-decisions-december-14);
    each schema key is still approved when it is added.
  - [x] **P1 you** Decide output subsections (transferred from open topic
    AT13, December 12, on Harbor's note): 83 outputs keep their name but
    move into a subsection only because a base sibling appeared, and 26
    move folders. Decided December 14: keep today's rule, applied against
    the full declared sibling set; these moves are explained deltas in
    each set's migration preview.
  - [x] December 11 scratch trial: workflow-first traits across all phases,
    broad themes, local-only signatures and nonblocking component warnings.
    Preserve old tmp evidence; label inferred character traits and logical
    workflow restrictions as proposals. Verify add-source/add-item/add-hero
    propagation without subscription edits; report coverage/dependency
    differences before considering production implementation. Twelve
    scenarios passed; read-only recheck reproduced 46,353 candidates.
    [Measured findings](../design/art-base-sets.md#scratch-trial-and-findings-december-11)
    are not production prompt/workflow parity or migration approval.
  - [x] Before BS1d, prove scene-linked video scope without subscription
    lists; missing references still error. Done in the December 11
    [standardisation prototype](../design/art-base-sets.md#standardisation-prototype-v2-december-11):
    a video keeps its explicit source scene; a scene unavailable to that
    character skips the video with an info diagnostic, and a scene that
    exists nowhere is an error.
  - [x] Before migration, resolve the later-phase order gap. v2 renders
    the retained later cards through the production prompt generator.
    The 436 that differed (December 11) all came from one prototype rule,
    "rotation convergence", which dropped 445 character overlays whose
    changes were only library picks (for example Angelica's own gown,
    jewelry and makeup on a showcase card). The user chose to keep
    character choices; with the overlays kept, all 4,450 retained prompts
    are byte-identical.
  - [ ] The user's re-review of the `fill` rule (shared items that declare
    the values each character fills).
  - [x] Angel classes (transferred from open topic AT11, December 11).
    Each Angel counters the class of the same-element rival (women: the
    Drakn Sisters; men: the Drakn Bound); the Neutral pair are Heralds.
    Recorded in the
    [Angel codex](../codex/heroes/angel_primes_codex.md#classes) and each
    Angel identity's `profile.class` (an optional schema key the user
    approved December 11); `audit codex` checks they agree.
    The class names are a starting proposal and may still be renamed.
    Seraphine (Paladin) now receives paladin holy plate through her class.
  - [x] **P2 you** Angel "WARDROBE TEST" cards (transferred from open
    topic AT10, December 11): 690 of the 1,299 Angel Primes `4_Wardrobe`
    cards carry "WARDROBE TEST" notes. Commit `dca010c18d` (October 8)
    spread wardrobe pieces across Angel cards to fill audit gaps. With
    classes in place, decide per family whether they become
    trait-selected base wardrobe, stay as kept character choices, or
    retire. The 10 class-armour cards among them are already settled.
    Closed December 22 (user): resolved by the BS5a wardrobe work; the
    remaining stale notes are
    [AT23](2026-12-10-art-open-topics.md#base-set-transfers-december-22).
  - [x] Before BS1d, prove
    [named sharing](../design/art-base-sets.md#character-owned-sources-and-named-sharing)
    in scratch: declared at `_hero.json`, phase, subfolder and workflow
    levels with nearest-wins and `character: self` narrowing (selected
    December 11); a rival receives later owner additions, `{HERO_DIR}`
    resolves to the owner and recipient-local recipes win. Proven
    December 11, with the borrowed `-as-<owner>` name.
  - [x] Standardisation prototype v2 (December 11): renames,
    retirements, shared celestial and heels, element and class gating, the
    Angel class settlement, the brand subject and Sovereign Test as the
    test workspace, with naming and prompt checks against production. The
    code now lives in the tracked
    [prototype folder](../../prototypes/art-workflow-sources/README.md);
    output stays in ignored scratch. Findings are in the design; follow-ups
    no exit criterion needs are AT12 and AT13 in the
    [open topics](2026-12-10-art-open-topics.md) (AT10 and AT11 moved
    here).

### BS1d Generator and trait validation

- [ ] **P1 either** BS1d Implement the unified model in the generator
  (Phase 1a since December 22). Table-driven scenes (G16) and the G12
  diagnostics they need moved to BS1g in the
  [Phase 1 plan](_archive/completed/2026-12-10-art-base-sets.md#bs1-prototype-in-sovereign-test-in-progress);
  scaffold retirement (step 1f, G15) is BS3c there, and the Drakn Bound
  migration and workspace deploys are BS5a and BS0 there. The remaining
  G changes, parity, proofs, provenance and the candidate report are
  Phase 1a's exit. Original scope:
  limited to Sovereign Test and fixtures, with no set migrations. The
  changes are specified as G1 to G17 in the
  [design](../design/art-base-sets.md#generator-changes-required-before-migration-december-12)
  (schema, validator, generator and proof per attribute); that table
  supersedes the older step list below where they differ. As Phase 1
  (December 12), BS1d continues past the fixtures through Harbor's steps:
  - 1c: G1 to G17 in small modules, with the provenance line and the
    identity-fallback proof;
  - 1d: parity on the whole tree;
  - 1e: migrate, then deploy and publish every family after the entry
    checklist;
  - 1f: retire all scaffolding (G15);
  - 1g: a short bug burn-down and the Phase 2 candidate report.

  Each migration is still previewed and approved per set. Phase 1 exit
  criteria:
  - parity on every set with no unsettled difference;
  - a reviewed deploy dry run, then deploy, refresh and publish for all
    families;
  - scaffolding, launchers, help and menu entries, scaffold tests,
    `check_kits` and `_kits` removed;
  - the new-character, new-recipe and new-pose proofs pass with zero
    character files;
  - a provenance line in every output's log, and the identity-fallback
    proof passes;
  - the Phase 2 candidate report produced.

  Steps:
  - One shared merge for pieces and recipes.
  - Sex sections for field overrides; explicit `when` for eligibility.
  - Cascading `_defaults.json`.
  - The pose catalog.
  - Item lists with audience filtering.
  - `when` trait filters read from the hero card, falling back to the
    identity `profile`. The December 11
    [trait-driven design](../design/art-base-sets.md#trait-driven-selection-december-11)
    supersedes include/exclude subscription lists and set profiles.
  - Character-local standalone/replace/extends recipes remain owner-only.
    Incompatible components warn without vetoing an eligible workflow.
  - Sovereign Test fixtures covering every phase:
    - a 6_Finish base
    - a wardrobe and a scene base with a hero adaptation
    - a scene-linked video with family defaults
  - A parity check: the prompts resolved from a factored tree must match
    today's.

  Any schema change needs the user's approval first.

- [ ] **P2 either** BS6d Trait validation: every trait a workflow/folder
  condition uses must resolve from the card or identity, with unknown and
  explicitly non-applicable traits distinguished.

### BS0c Input layout and remaining photos

- [ ] **P2 you** BS0c The rest of BS0b's original scope (split from BS0b on
  December 22): Angel Primes inputs beyond the defaults, replacement of male
  placeholder photos, an original for each top-tier card (angels, sisters,
  bound heroes, dragons), resolving `inputs-changed` workflows and recording
  settled Primes. Includes the flat input layout (`Sisters\<character>\`,
  `Angels\<character>\`, `Models\<person>\`) with relative `photos` paths
  and LoadImage values, replacing the hero-prefixed copies. History and the
  re-pointing order are under
  [BS0b](_archive/completed/2026-12-10-art-base-sets.md#bs0-carried-from-the-source-driven-plan);
  use the supported `inputs` commands and the
  [original photos runbook](../art/original-photos.md).
  December 23 (user): add a supported `inputs` option that re-points
  workflows still loading a hero's superseded photos (the interim
  `<hero>_(image|shot)_<id>` copies, a removed photo) to the configured
  photo, preserving render picks, placeholders and hand-made workflows;
  today it is the one-off driver in
  [Q-9ef732fda074-4](../collab/2026-12-22-harbor-beacon-sync/messages/20261223T233635Z-agent-9ef732fda074-interim-photo-repoint.md).

### BS2 Analysis

- [ ] **P2 either** BS2a Per-field intent/drift pass for 4_Wardrobe and
  5_Scenes; decide standard versus character outfits and whether scenes
  have standard recipes. Include the two December 9 outfit-proof deltas:
  the celestial pattern (Female uses `alpha-reference-human`, the sisters
  `bare-human`) and makeup (Female `soft-natural`, hero Prime
  `dewy-skin-no-makeup`). This supersedes WFC3's per-hero outfit rollout,
  including the outfits still pending for the other 19 heroes and male
  Angel Prime outfits. Generated outfits keep one pose group per 1_Alpha
  folder (`validate_data.check_alpha_groups`).
- [ ] **P2 either** BS2b Place the 30 recipes excluded from bases (per-set
  bases or per-set values, for example the sisters' celestial armor).
  December 16: per-set bases (`<group>/{sex}`) and list fallback are
  delivered and used by the Angels and Sisters (BS5a). The celestial and heels
  recipes are placed. The remaining Alpha Prime custom-policy and Angel
  swimwear recipes stay open.

- [ ] **P2 either** BS2e Drift cleanup after the unified model works,
  incremental and prompt-compared; the
  [review decisions](../design/art-base-sets.md#review-decisions-qa-december-10)
  own the rules. Tasks:
  - Retire the 11 duplicate outfit cards and swap their references.
  - Rename the `robe`, `cowgirl` and `yoga` outfit folders to their items.
  - Tag the 24 untagged garments before the full catalog turns on.
  - Merge `footwear` and `legs_feet` into one feet-only slot, and review
    the hosiery piece.
  - Give each Prime, Bare and Footwear folder one frame, folding the 41
    frame-changing pose variants.
  - Review, one at a time, any pose or garment text that carries details
    needed to drive the render.
  - Add the neutral `ownChest` key detail (bust for female, chest for
    male). Converge the 7 `ownBust`/`chest` Edit recipes, the 6 custom-edit
    pairs, the male ordered Prime and `enhance-pose` onto shared recipes.
  - Retire the 32 experiment variants in 2_Studies (previewed deletion).
  - ~~Rename the generic heroes from `female` and `male` to Evette and
    Kris.~~ Reversed December 14: the generic heroes keep their names.
  - Apply the December 11 standardisation (see the
    [design](../design/art-base-sets.md#standardisation-prototype-v2-december-11)):
    retire `ponytail-test` (removed from the female base and Sarazin repo
    output December 15; Drakness and installed copies remain) and the Angel
    class-armour wardrobe tests; share
    celestial and heels; rename heels and barefoot placeholders after their
    art; gate the Sister pieces by element or class; move test material to
    Sovereign Test.

### BS3 Bindings in the set file

- [ ] **P2 either** BS3a `comfy_workflows.hero_homes()` reads set files
  instead of scanning generated prompts.
- [ ] **P2 either** BS3b Derive `heroArt` from the set file and remove it
  from cards as each set migrates; move divisions from
  `_settings/groups.json` into set files.

### BS4 Refresh-speed prerequisites

- BS4a moved to SC4 in the
  [ST ComfyUI tools plan](2026-12-30-st-comfyui-tools.md) (December 30,
  user, final branch review: one owner for regeneration speed and
  ergonomics); the record below is kept as history.
  Speed up refresh before full catalogs multiply
  sources about 3.9 times. Decided December 14: each workspace installs
  the full eligible static catalogue (no allowlist or cap), so refresh
  speed carries the growth until V2. Baseline: a no-change full refresh
  takes 8.6 minutes (prompts 3.0, make 0.9, deploy 4.4); evidence is in the
  archived plan's
  [refresh speed](_archive/completed/2026-12-03-source-driven-art-pipeline.md#refresh-speed-december-9)
  section. Options, measured cost first:
  - Prompts: skip unchanged sources using per-prompt dependency records
    (source, assemblies, templates and settings read), so moves and
    re-references stay correct. Defaults built into code are the stale-hit
    risk. Medium effort.
  - Deploy in large workspaces (about 1 minute for Angel Primes, Qwen):
    compare only files whose repo graph changed, or size and modification
    time first. Medium effort.
  - One deploy per workspace for all engines instead of one per engine,
    keeping per-engine labels and timings. Small-to-medium effort.

## Later: arrival and non-human coverage

Sovereign Dawn, Elder Dragons and the brand set migrate here (December 22),
not in Phase 1.

### BS6 Arrival and non-human coverage (round 10)

Decided in the
[landscape review](../design/art-base-sets.md#landscape-review-round-10-december-10).
Each step is prototyped in ignored `tmp\` with parity first; schema
changes need the user's approval.

- [ ] **P2 either** BS6a Card-driven card art: one recipe per card
  category expands over the matching gameplay cards, replacing the 174
  Sovereign Dawn stubs; a new gameplay card gets art automatically.
- [ ] **P2 either** BS6b One shared element table (magic colour, effects
  flavour, lair, hoard, domain background) read through tokens; it absorbs
  the card-art `elements` table and the `scene-recipes.json` domain rules.
  Started in BS5a item 2: `data/art/elements/` holds the showcase effects
  wording per element (`{{ELEMENT_<FIELD>}}`). Still to fold in: magic
  colour, lair, hoard, domain background, the card-art `elements` and the
  brand `elements` motifs.
- [ ] **P2 either** BS6c Elder Dragons on a `dragon` base driven by the
  element table, keeping only each dragon's own pose and effects flavour.
- BS6d transferred December 22 to the Phase 1a tasks above, with G1.
- [ ] **P3 either** BS6e Pets and companions: companion pieces from the pet
  and dragon identities, and art links for the 10 pet unit cards.
- [ ] **P3 you** BS6f The 15 Epic and Legendary heroes: art identities and
  card traits (sex, race, class) so they join as photo-likeness heroes.
  At least three are creatures (Leviathan, Granite, Stone Sentinel; Titan
  unclear) and need the text-to-image route instead (self-review O1).
- [ ] **P3 either** BS6g Give the Sovereign Territories brand set a role.
  Selected December 11: the brand is its own subject, independent of
  characters and classes ("It is it's own thing independent of characters,
  classes and other things"). The prototype gives it `_subject.json`, no
  traits and no base set; schema and migration remain.

## Phase 2: optimize, standardize and reduce

### BS7 Optimize, standardize and reduce

Held until every Phase 1a exit criterion above is met. Prompts change on
purpose here. Each step shows a prompt diff and the affected outputs,
and the user approves content changes per family. Source: Harbor's
two-phase plan in the
[review brief](../collab/_archive/completed/2026-12-10-art-base-sets-review/messages/20261211T044420Z-agent-988b0aa1a698-review-brief.md)
and the user's December 12 direction; see the
[design](../design/art-base-sets.md#two-phases-december-12).

- [ ] **P2 you** BS7a Decide which layer owns which default (base set,
  set, folder `_defaults.json`, character, recipe). Also decide where the
  scene table lives, and whether looks live in the identity
  (`art.looks`) or a sibling file. Record the answers in the design.
- [ ] **P2 either** BS7b Make names and tags consistent, including the key
  merges M1 to M5 (Q-503232aea58b-8), before anything references looks.
  Include the sex-tagging pass for female-looking pieces that reach men
  (v3b: 1,844 warnings, 308 heels selections; the warnings stay visible
  until then).
- [ ] **P2 either** BS7c Add named character looks (`default`, `robe`,
  `battle`, `lineup`, `signature`, including a signature pose). Fold the
  `art.default*` identity fields into `default`, keeping them as aliases
  for one release. Absorb each character's `scenePicks` into its looks
  rather than keeping a second copy.
- [ ] **P2 you** BS7d Tooling proposes looks from the Phase 1 candidate
  report; the user approves each before any recipe uses it.
- [ ] **P2 either** BS7e Rewrite recipes to name looks, one family at a
  time, including the per-family curation from BS2f.
- [ ] **P3 either** BS7f Push the remaining repetition up into set and
  folder defaults, including whatever v3 did not absorb.
- [ ] **P3 either** BS7g Give every character signature looks and poses,
  remove the aliases, and remove overlays that only repeat a look.

Phase 2 exit criteria:

- the layer-ownership rules are in the design and the validator enforces
  them;
- names and tags are consistent;
- every character has `default` and `signature` looks;
- repeated picks have fallen to a level the user accepts;
- a new scene can be written with look names only.

- [ ] **P2 either** BS2f (Phase 2 since December 22) Later-phase rollout
  after each set migrates, one
  family at a time. December 12 split: migrating each family is Phase 1
  (BS1d step 1e), with prompts matching the settled outputs. The
  per-family curation below is Phase 2 content work (BS7) and starts
  only after Phase 1 closes. For each family:
  - curate its base by character type
  - declare intentional workflow/folder `when` conditions without
    introducing per-hero subscription lists
  - keep each character's own choices (gown, jewelry, makeup picks) as
    small character overlays; converge one only when the user curates it
    (December 11). A newly added shared item has no overlay, so every
    character gets its defaults until an override is curated

  Each step shows a dry-run diff and a count of added and removed
  workflows for the user's approval. Signature recipes and her own pieces
  are never touched. Source: rounds 7 to 9 of the
  [design](../design/art-base-sets.md#later-phases-end-to-end-qa-rounds-7-to-9-december-10).

## Transfers in (December 22)

From the [art base sets plan](_archive/completed/2026-12-10-art-base-sets.md), which keeps
plain-text transfer records:

| Source | Destination | Note |
| --- | --- | --- |
| BS1e | BS1e | Entry review; item d closed, notes to AT23 |
| BS1d (except G16 and its G12 part) | BS1d | G16 and G12 became BS1g in Phase 1 |
| BS6d | BS1d section | Joins Phase 1a with G1 |
| BS0b (layout, males, originals) | BS0c | Phase 1 keeps the missing default photos |
| BS2a, BS2b, BS2e | BS2 | Unchanged |
| BS3a, BS3b | BS3 | Unchanged |
| BS4a | BS4 | Unchanged |
| BS6 (except BS6d) | Later section | With the Dawn, Dragons and brand migrations |
| BS7, BS2f | Phase 2 section | Unchanged |
