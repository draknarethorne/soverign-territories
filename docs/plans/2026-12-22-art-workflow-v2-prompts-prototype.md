# 2026-12-22: Workflow V2 runtime prompts prototype

**Status:** holding (workflow stream). **Gate:** the
[art base sets plan](_archive/completed/2026-12-10-art-base-sets.md)'s
[Phase 1 exit](_archive/completed/2026-12-10-art-base-sets.md#phase-1-rescope-and-exit-december-22),
including Harbor's independent generation and deploy check. Its order
relative to the [Phase 1a plan](2026-12-22-art-base-sets-phase-1a.md) is chosen at that gate.
Implementation runs on a separate branch.

**Stream:** the workflow stream (Beacon leads).

**Design:** the
[Workflow V2 design](../design/art-base-sets.md#prompt-realization-and-runtime-choice-prototype-december-22)
owns the requirements; the
[prototype handoff](../handoffs/2026-12-22-art-workflow-vnext/README.md)
holds the entry context. This plan orders the work.

## Outcome

Workflows can realize prompts at runtime in ComfyUI from the same art data:
fully server-generated prompts and prompts with deliberately declared tokens
left for ComfyUI-side substitution, with runtime choices such as poses and
output paths and names that match their static twins. The supported
filename, naming and folder-queue nodes and the V2 templates (BS8c in the
base-set plan) are the foundation; they do not compose prompts.

## Template generations (December 22, user)

- **V2 is locked.** The V2 templates, their per-engine layouts and the
  generated V2 workflows deployed in the December 22 flash are the stable
  baseline. Fixes keep their nodes, names and layout unless a reviewed
  change says otherwise.
- **Runtime prompts are V3.** This prototype produces a new template
  generation rather than changing V2: V3 templates, with their conversion
  and tooling in their own module (`tools/workflows/v3_workflows.py`,
  alongside `v2_workflows.py`). V1-only code in `comfy_workflows.py` is
  sunset as V2 and V3 take over.
- **New models are tested on Harbor's machine first.** Candidate
  templates and models (Flux 3, Ideogram, SenseNova and MiniMax image
  editing) are compared against the current Qwen edits there, including
  speed, before any is brought into the supported set. Flux 2 is retired
  (its templates are archived).
- For new templates, settle the layout before generating at scale, so a
  later layout change does not need a full rebuild.

User source (verbatim): "I'll want to ensure I test new templates on the
other machine while we're also working on more dynamic prompts which is
really I think a V3 exerecise in templates so we lock down what is V2."

## V3 direction (December 24, user)

Inputs to AT20 and BS8a, not yet decisions. The aim is far fewer
pre-generated workflows and more choice at run time:

- **Runtime injection nodes.** Custom nodes add poses, backgrounds,
  camera and similar pieces to the prompt inside ComfyUI, chosen in the
  GUI from lists. That reduces the number of prompts, including the
  `0_Edit` variants and other "static" areas, and lets the user pick a
  different background phrase, scene or theme per run.
- **Data read at run time.** The nodes read the art data JSON directly,
  possibly from a published, shared directory, and compose what the CLI
  generator composes today. The art data stays the one source; templates
  do not copy its text.
- **One engine for GUI and CLI.** The same data and composition back a
  CLI that queues runs through the ComfyUI API, should a project GUI ever
  be needed. ComfyUI's own batching may be enough.
- **Open problem: a character's whole series in one go.** ComfyUI can
  batch one workflow but not run many workflows for one character. Options
  to explore: a ComfyUI app, or one workflow that steps through a series
  of scenes, wardrobes and so on from the data files.
- **Prompt tuning continues in parallel.** The user is editing art data
  while testing prompts with Beacon (for example, adding high heels and
  adjusting custom edit policies), alongside the new templates.
- **Tagged workflows, not one universal workflow.** The user still wants
  a series of pre-generated workflows. They would carry `{{tags}}` that
  are filled from the art data at run time. The data can already be
  traversed: cast categories (Sisters, Angels, Models, People) lead to
  heroes, and a hero's `_sets` lead to its workflows and the template each
  one uses. So the nodes could find and render everything at run time.
  This needs more thought; there are several possible routes.

### Harbor commentary (ideas, not decisions)

One possible shape, for discussion. Each point reuses something that
exists today.

1. **Tagged skeletons.** The generator keeps writing a series of
   workflows. Instead of fully resolved text, each prompt keeps the
   generator's assembly order, with tagged slots such as
   `{{scene.background}}`, `{{pose}}`, `{{camera}}` and `{{wardrobe}}`.
   - Generate one skeleton per template, phase and series, not per
     character and scene, so the file count falls sharply.
   - Fixed wording stays in place so that the intended order and repeated
     anchors survive.
   - Double braces avoid a clash with ComfyUI's `{a|b}` dynamic-prompt
     syntax.
2. **One resolver library, two callers.** Split the prompt composition the
   CLI generator does today into an importable library.
   - The ComfyUI node and the CLI both call it, so a run-time prompt and a
     pre-generated V2 prompt for the same choices are the same text.
   - A parity test can check this before V3 replaces V2.
   - The node is installed alongside the existing filename node, with the
     same `nodes -w ... --apply` path.
3. **Selector nodes.** Lists come from the same traversal the generator
   uses: cast category, then hero, then `_sets`/`_base_sets`, then
   scene, wardrobe, pose and background choices.
   - ComfyUI builds combo lists when node definitions load. Lists that
     depend on an earlier choice (hero, then that hero's scenes) need a
     small front-end extension or a refresh.
   - A missing or unknown tag should stop the run, not render a blank.
4. **Published data snapshot.** Nodes read a read-only, versioned export
   of `data/art`, not the working tree, so edits in progress don't leak
   into renders.
   - The snapshot's manifest hash and the chosen tags go into the image
     metadata (the filename node already writes metadata), so any image
     can be reproduced.
   - Publishing is a launcher step that runs after `check.cmd`.
5. **A whole series for one character.** Two levels:
   - *Same template:* a series node outputs a list of resolved prompts
     (ComfyUI list outputs). One queued workflow then renders every scene
     or wardrobe in turn for one hero.
   - *Mixed templates:* a CLI reads the hero's `_sets`, fills each
     skeleton and queues it through the ComfyUI `/prompt` API. This is
     the "run all of a character" gap. A ComfyUI app could later wrap
     the same call.
6. **Risks to settle first:**
   - which tags are slots and which wording stays fixed;
   - how custom policies and variants (for example `_Custom`
     backgrounds) map to slots;
   - data load time and caching inside ComfyUI;
   - keeping seeds deterministic when a list drives the batch;
   - not copying curated art text into templates.

## Tasks

- [ ] **P2 either** AT20 Design the next art-workflow prototype around the
  supported V2 templates and ComfyUI custom nodes. Preserve the two requested
  prompt paths: fully server-generated prompts, and prompts with only
  deliberately declared tags/tokens left for ComfyUI-side substitution.
  Decide the token/data contract, composition boundary, prompt ordering,
  runtime choices (including poses), opt-in/fallback behavior and output
  naming/path parity before implementation. Treat the current filename,
  naming and folder-queue nodes as separate supported foundations; the queue
  node batches images and does not compose prompts. Keep the existing art
  source data authoritative and do not duplicate hand-curated prompt text in
  templates. **Gate:** base-set Phase 1 closes and Harbor independently
  verifies generation and deployment (December 22). Start implementation
  only on a separate branch after the design decisions and focused
  acceptance fixtures are approved.
  Evidence and canonical requirements: the
  [Workflow V2 design](../design/art-base-sets.md#prompt-realization-and-runtime-choice-prototype-december-22)
  and the [prototype handoff](../handoffs/2026-12-22-art-workflow-vnext/README.md).

- [ ] **P3 you** BS8a Complete the runtime prompt design after the current
  base-set sequence: define the roles of the supported V2 templates and
  nodes; preserve fully server-generated prompts alongside any explicitly
  declared ComfyUI-substituted tags; decide runtime choices (poses and other
  data-backed variants), prompt ordering, static fallback, opt-in and output
  path/name parity. Keep open questions and acceptance gates in AT20 until
  the design is reviewed.
- [ ] **P3 either** BS8b Generator support: emit static or V2 workflows per
  set from the same art data, export each choice list from data rather
  than retyping it in ComfyUI, and reuse the Phase 1 assembler.

- [ ] **P3 either** BS8d Later and optional: add only the source ID to
  assigned-character workspaces, once the identity record exists
  ([AT14](2026-12-10-art-open-topics.md)).

## Transfers in (December 22)

| Source | Destination | Note |
| --- | --- | --- |
| [AT20](2026-12-10-art-open-topics.md#workflow-v2-prototype-next-phase-december-22) | AT20 | Gate updated to the Phase 1 exit |
| BS8a, BS8b, BS8d ([base-set plan](_archive/completed/2026-12-10-art-base-sets.md#bs8-workflow-v2-naming-folder-queue-and-templates)) | BS8a, BS8b, BS8d | Unchanged |

## Transfers from the candidate templates plan (December 30)

Harbor moved the prompt, pose and template items from the
[candidate templates plan](_archive/completed/2026-12-22-art-candidate-templates.md) here, so
V3 has one home (user choice, December 30: split, with poses leading).
The ST sidebar and tool items went to the
[ST ComfyUI tools plan](2026-12-30-st-comfyui-tools.md). The user wants V3
to start officially once that branch closes; confirm this plan's gate
then. Learning behind these tasks:
[art prompts and engines](../design/art-prompt-engines.md) and the
[art engine trials](../analysis/art-engines/README.md).

- [ ] **P1 ai+you** PV1 Poses injected at queue time, the first V3 task
  (ahead of the rest of AT20). One pose wording edit then reaches every
  workflow, and any pose works in any workflow rather than only where a
  pose file was pre-generated. Poses own the feet wording: Qwen21 follows
  text literally, so an outfit's feet line overrode the three-quarter
  turn until the December 29 wording change in
  `data/art/studio/views/body/three-quarter-studio.json` and
  `barefoot-a-pose.json`. Same pose data feeds the CLI generator
  (the resolver library in Harbor's commentary above).
- [ ] **P2 ai+you** PV2 Qwen21 prompt trimming: find cues in the KEY
  workflows that were added only to steer plain Qwen and that Qwen21
  follows too literally, then trim them one proven cue at a time
  ([direction](../design/art-prompt-engines.md#direction)).
- [ ] **P2 ai+you** PV3 A deliberate bare-feet cue: bare feet come out on
  tiptoe, which the user prefers to flat feet, but by accident. Add a cue,
  especially in the KEY workflows, after a scratch test on Qwen21 and
  Qwen.
- [ ] **P2 ai** PV4 Hide workflows from generation but keep them: a data
  or configuration switch so weaker workflows stop being generated while
  staying in the sources to bring back.
- [ ] **P2 ai+you** PV5 Qwen21 as the standard engine (candidate NT6 and
  NT9c). User direction (December 30): keep plain Qwen, upgraded with
  Compare Images and the other nodes, so it stays available; a workflow
  opened and run by hand should be the Qwen21 one; rethink how the
  folders are organized. Every V3 image template carries Compare Images
  (December 29).
- [ ] **P3 ai** PV6 V3 template gaps found by the ST Upgrade survey
  (December 30): text-to-image workflows (no V2 text template) and
  workflows with two image loaders are reported but not upgraded.

## Generator and ComfyUI consistency (December 30, Beacon)

A read-only discovery pass compared the generator, `data/art`, the ST
nodes and panels, and the earlier V2 design. It was run at `d444756cab`.
Nothing was changed. The user's answers follow the findings.

### Findings

- **Pose variants multiply workflows.** `female/1_Alpha/4_Outfits` holds
  707 workflows: 174 primary, 174 `-3qg`, 173 `-3qr`, 173 `-crouch` and
  13 `-a`. They wear 163 distinct `components.wearing` values. Leaving
  out `wearing`, `view`, `legs_feet` and `pose`, the 707 files reduce to 10
  distinct recipes, and one recipe covers 516 of them. Four
  `studio/views/body` pieces account for 695 of the views.
- **There is no published pose list.** The `_base_sets/<base>/poses.json`
  catalogue in the [authoring reference](../design/art-base-sets-authoring.md)
  exists only in the prototype (the BS1 target). Production cards are
  expanded files, and nothing publishes pose choices to ComfyUI.
- **"Pose" spans two slots.** Cards use `view` (905 uses) and `pose`
  (988 uses). Verified against the templates and the rendered prompts in
  `prompts/` (December 30):
  - `Pose: {{VIEW}}` is labelled in `alpha-reference`, `edit-cleanup`,
    `edit-reference`, `prime-outfit-reference` and
    `outfit-replace-reference`. It is an optional `?Pose: {{VIEW}}` line in
    `bare-*` and `footwear-preserve-reference`.
  - `{{VIEW}}` sits on its own line in `pose-female/male-human`,
    `head-human`, `head-direction-reference` and `pose-view-human`. The
    view text supplies its own lead-in; for example, Angelica's Prime
    renders `Standing A-pose: upright, feet apart, ...`.
  - `Pose: {{POSE}}` is labelled in `motion-*` and
    `scene-replace-reference`. `{{POSE}}` is bare text in the showcase
    and other scene templates.
  - A rendered scene pose can carry gaze and expression; for example,
    Angelica's `Replace_Scene_Glamour` includes "eyes to camera. alluring,
    confident; lips slightly parted". That bears on the Pose and
    Expression boundary.
  - `Figure:` is not a pose. `Figure: {{FIGURE}}` appears only in
    `pose-female/male-human` and two `experiments` templates.
    `tokens_for` in `gen_prompt.py` joins the character's physique fields
    in a fixed order, plus any distinguishing marks:
    - female: build, torso, bust, arms, hips, legs;
    - male: build, chest, arms, waist, legs.

    Fields promoted to the Critical details block are left out. Hair has
    its own `Hair:` line. Rendered lines carry whatever those curated
    fields hold, for example limbs, hands and pelvic-area shading. A scan
    of every rendered `Figure:` line in `prompts/` (1,826 lines) found no
    pose, gesture or expression. The only stance wording is in Sandalyn's
    curated legs text, which ends "and a steady stance". It renders in all
    four of her `Bare_Base` prompts: the primary, `3QG`, `3QR` and
    `Crouch`. It is left as is for the user to judge.
- **Labels drift per slot.**
  - `{{BACKGROUND}}` is labelled `Background:`, `Environment:` (scenes),
    `Studio backdrop:`, `Location:` (showcase), `Background and
    lighting:` (reference edits) or `Lair:` (dragons).
  - `{{WEARING}}` is labelled `Wearing:`, `Wearing` without a colon
    (wardrobe, showcase and scenes) or `Clothing:`, or sits inline in
    `Result: she is wearing {{WEARING}}` (`bare-*`).
  - The generator has no slot-to-label table: labels are template text, and
    `gen_prompt.py` maps component keys to `{{TOKENS}}` (`SLOT_DEFAULTS`,
    the `legs_feet` to `footwear` remap).
  - Per the user, unlabelled tags and label variants come partly from
    drift and quick one-off fixes, between older and newer templates. The
    templates and art were tuned for plain Qwen. Which form works best
    with Qwen21, the new standard, is untested, and some template and art
    adjustments are already known to be needed.
- **Combined tags may resist swapping.** A single `{{TAG}}` can join
  several items, so swapping one choice can also replace or drop others.
  The [combined-tag survey](#combined-tags-survey-december-30-beacon)
  below covers every combining mechanism in the generator.
- **Engines already have one home.** `workflows/workspaces.json` feeds
  `source_naming.engine_registry()`, the generated `web/engines.js` and
  `st-engine-choices.json`. The Python node reads `engines.js`.
- **Hard-coded duplicates remain:**
  - Filename presets and tokens in `filename_node/naming.py`,
    `v2_workflows.py` and `web/compose.js`.
  - Stage words in `STAGE_WORDS` (`comfy_workflows.py`) and
    `art_layout.py`, alongside `_schema/stages.json`.
  - Loader and saver node-type lists in both `naming.py` and `compose.js`.
- **The prefix rule exists in three implementations:**
  - The generator: `prompt_index` and `source_naming`, written by
    `patch_wf`.
  - Client composition: `enginePrefix`.
  - The node: `resolve_prefix` and `build_prefix`.

  SC13 in the [ST tools plan](2026-12-30-st-comfyui-tools.md) is
  converging them.
- **Nothing is swappable at runtime yet.** The panels swap engines and
  the prefix, never prompt lines. The generator bakes every slot into the
  prompt text and exports no choice lists.

### Combined-tags survey (December 30, Beacon)

This survey covers every place where `gen_prompt.py` joins several items
into one token. Each mechanism was traced in the code, then counted across
the 2,176 cards that have components, with each piece resolved by the
generator's own `load_piece`. The rendered results were checked in
`prompts/`. Only one template line holds two slot tokens:
`card-art.txt` puts `{{FRAMING}}` and `{{BACKGROUND}}` together. Apart from
that, the combining happens inside tokens, not on template lines.

1. **A multi-field piece is joined into its slot.**
   `resolve_components_tokens` joins all of a piece's content fields
   with spaces, so each slot gets exactly one token. Today this affects
   only motion pieces in the `pose` slot: 44 motions across 516 cards. The
   joined fields, in order, are editorial, breeze, body, head, gaze,
   expression, pose and extras.
   - The same data is already expanded in another template.
     `motion-human.txt` loads the motion as a whole `component` and
     renders it as `Body:`, `Head:`, `Gaze:`, `Expression:` and `Pose:`
     lines, with editorial and breeze on lines of their own.
   - Angelica's `Motion_Arching_Twist` prompt shows those labelled lines.
     Her `Replace_Scene_Glamour` prompt shows one 80-word `Pose:` line
     that also carries the editorial style, "Light breeze", the gaze and
     the expression.
   - Partial swapping exists already. The fields marked `overridable` in
     `_schema/field-vocabulary.json` (gaze and expression) are replaced
     inside the joined text when a card sets `components.gaze` or
     `components.expression`. A value starting with `+` extends the
     default instead.
2. **Character fields are joined.** `tokens_for` builds these tokens:
   - `{{FIGURE}}` and `{{FIGURE_FRAME}}`: the physique fields. Cards use
     them as a literal `body` value 716 times.
   - `{{HAIR}}`: the hair colour plus a highlights piece.
   - The hair line: hairstyle plus the hair piece's breeze.
   - `{{FACE_STYLE}}`: eyeshadow, blush and brows from one phrase.
   - `{{KEY_BLOCK}}`: already one labelled line per detail.

   These are identity, not runtime choices. The exceptions are the
   hairstyle, makeup, and the standard figure profile (`figureProfile`).
3. **Set pieces are joined.** A piece with `includes` joins the
   descriptions of the pieces it lists with "; ". This appears in 17
   jewelry cards and 15 wearing cards. A set is one choice, so this is
   probably fine as a unit.
4. **Tokens nest inside piece text** (one slot depends on another).
   - `wearing` contains `{{FOOTWEAR}}` (101 cards) and `{{SHEEN}}` (27).
   - `underlayer` contains `{{FOOTWEAR}}` (46) and `{{SHEEN}}` (16).
   - `body` contains `{{FIGURE_FRAME}}` (673) or `{{FIGURE}}` (43).
   - `hair_policy` contains `{{HAIRSTYLE}}`, and literal `key_block`
     values contain `{{HAIR}}`.

   Swapping footwear therefore re-renders text inside Wearing.
5. **Character palette tokens sit inside choices.** Wardrobe, jewelry,
   headwear and props carry `{{PRIMARY}}` (1,581 wearing uses),
   `{{METAL}}`, `{{ACCENT_SOFT}}`, `{{GEM}}` and `{{MAGIC}}`. Makeup
   carries `{{LIP}}`, `{{EYESHADOW}}` and `{{LASH}}`. So a pre-rendered
   outfit fragment is specific to one character, unless the client fills
   in the palette.
6. **Pose wording sits in other slots.**
   - 28 literal `effects` values in the backstage scenes carry pose, gaze
     or expression. One example: "laughing over the shoulder toward the
     camera".
   - Fixed template text sets a gaze too: the `Eyes:` line in
     `pose-*-human` says "looking straight at the camera".
   - View pieces set the head turn and the feet: `three-quarter-studio`
     includes "feet balanced for the selected footwear".
7. **Legacy aliases are remapped by code.**
   - `legs_feet` becomes `{{FOOTWEAR}}` when the template has no
     `{{LEGS_FEET}}` token.
   - `clothing` and `clothing_policy` become `{{WEARING}}`.
   - `makeup` becomes `{{MAKEUP_LINE}}` and `{{FACE_STYLE}}`.

**Proposed resolution path (user idea, December 30): expand, don't
concatenate.** This is a proposal for PV7, not a decision.
- The generator renders each field of a piece on its own labelled line,
  as `motion-human.txt` already does, instead of one joined string. Each
  labelled line then becomes one swap span, and the fields become
  candidate choices.
- Scenes would render a motion as Body, Head, Gaze, Expression and Pose
  lines. Pose and Expression then swap without conflict, and the existing
  override registry stays the merge rule.
- `Figure:` could be expanded the same way, into build, torso, bust,
  arms, hips and legs lines. Whether those lines are ever swappable, or
  are only split for clarity and Qwen21 tuning, is a user question.
- Nested and palette tokens (items 4 and 5) need a rule. Either the
  client fills them from a published per-character token map, or each
  character gets its own fragment lists.
- Pose wording in other slots (item 6) needs curated data or template
  edits by the user.

Every change of label or line split is tested on Qwen21 before it
becomes the standard.

**Combined-tag decisions (user, December 30):**
1. **Motion in scenes:** render a motion as `Body:`, `Head:`, `Gaze:`,
   `Expression:` and `Pose:` lines, as `motion-human.txt` does, with
   editorial and breeze on their own lines. This is the more standard
   approach. Test it first, so that it does not complicate a scene's
   underlying art.
2. **Figure:** split it into the standard tags that already exist. Some
   of the resulting lines will be swappable; which ones is decided as the
   work proceeds.
3. **Colour and nested tokens:** choice fragments keep `{{PRIMARY}}`,
   `{{METAL}}`, `{{FOOTWEAR}}` and similar tokens. Each workflow carries
   its character's token map, and the client fills the tokens after a
   swap.
4. **Pose wording in other slots:** Beacon proposes moving that wording
   into the pose, expression and gaze slots, for user review. This covers
   the 28 backstage `effects` values and the fixed gaze lines in
   templates.

**Option raised by the user: unwind the concatenation.** Fix every
template and the `data/art` usage so that each tag is used in one
consistent way.
- It would simplify the generator and the list of tags, but it is a
  larger task and may expose other gaps.
- The joined strings existed as a shortcut, so older templates kept
  working without template changes.
- Do it where a swappable tag needs it.

Beacon recommends unwinding one slot at a time, when that slot becomes
swappable (poses first, then wardrobe). Each step is compared with the
rendered output from before, and the joining code for that slot is
retired once no template needs it. Unwinding everything at once is
reconsidered only if this per-slot approach stalls.

### Decisions (user, December 30)

1. **Swap mechanism: pre-rendered fragments.**
   - The generator publishes a choices JSON with text already rendered by
     the one assembler for each choice.
   - The prompt marks each swappable slot's span. ST Queue and Queue
     Folder replace the span.
   - A deployed workflow stays fully runnable with ComfyUI's own Run, using
     the choices it was generated with. The ST tools only offer overrides.
   - Workflows that differ only in a swappable slot collapse into one.
2. **Simple, separate choices.**
   - Pose and Expression are separate dropdowns that must not conflict.
   - Templates need one naming standard per slot. Some templates merge
     pose and expression today, on purpose or by drift. The standard and
     the pose/view boundary are still open (PV7).
3. **One spelling per label.** Every swappable slot has a labelled line
   with one label spelling.
4. **Choice sources:** all three kinds are needed:
   - explicit lists in a `_set` or `_base_set`;
   - directory pointers, such as `data/art/wardrobe/dresses`, with
     optional filters;
   - catalogues such as `poses.json`.

   The amount of `data/art` offered stays curated and simple to declare.
   For example, the female base set offers dresses and gowns, and a `_set`
   adds bikinis. Simple global items (expressions, motions) may always be
   available from the catalogue.
5. **Naming:** a chosen pose becomes `{variant}`; the other path parts
   come from the prefix node. Revisit this after SC13 settles.
6. **Order:**
   - Poses first, then wardrobes and the other blown-out lower stages.
     Background and environment come after those.
   - Curated workflows stay pre-generated with their choices built in
     (scenes, character-specific wardrobes and signature outfits), but
     still allow overrides.
   - For now every swappable slot is open in every pre-generated workflow.
     Protecting a slot is an open topic
     ([AT29](2026-12-10-art-open-topics.md#branch-close-transfers-december-30)).
7. **Outfit and pose are separate choices in one workflow** (December 30,
   evening). The view is part of the pre-wired pose, not an outfit × view
   product, so the per-view `4_Outfits` copies (such as `-3qg`) collapse
   into one workflow with an outfit dropdown and a pose dropdown.
8. **Footwear:** the outfit sets the default footwear, and a separate
   Footwear dropdown can override it.
9. **Wardrobe folders get tidied** so that a directory pointer yields
   clean choice lists.
10. **Body overrides** (bust and other figure items) are fixed for named
    characters, whose main `.json` defines them. Generic test subjects
    (Female, Male, Sarazin, Nizaras) should be more flexible, because they
    test incoming characters.
11. **Gaze is a swappable dropdown.** The fixed gaze lines in templates
    are removed in favour of the Gaze slot.
12. **Pilot:** whichever of outfits or poses is simpler and proves the
    dropdown and swap path. Beacon recommends outfits (see below).

**Pilot evidence (Beacon, read on December 30 from
`alpha-outfit-athletic-leggings-and-crop-top-3qg.json`,
`alpha-reference-human.txt` and
`wardrobe/swimwear/athletic/leggings-and-crop-top.json`):**

- Outfits are the simpler pilot. `Wearing:` and `Footwear:` are already
  their own labelled lines, filled by one piece each with no joining.
  Poses touch `Pose: {{VIEW}}`, `Gesture:`, `Gaze:` and `Expression:`,
  plus the motion joins and fixed gaze lines.
- Each choice needs a negative fragment as well. The template has
  `{{WEARING_NEG}}` and `{{LEGS_FEET_NEG}}` spans that must swap with the
  positive text.
- Optional lines (`?Wearing:`) disappear when empty, so a span marker
  must survive an empty choice.
- The wearing text embeds footwear ("matching flat trainers") while
  `legs_feet` picks canvas sneakers. A Footwear override would conflict,
  so footwear wording in wearing pieces is another leak to move (like
  survey item 6).
- The piece sits under `wardrobe/swimwear/athletic` and declares
  `compatibleStages: ["pose"]`, yet an alpha card uses it. Folder tidying
  and any stage filter on choice lists need to agree.
- The wearing text carries palette tokens (`{{PRIMARY}}`, `{{METAL}}`),
  so the client's token map is needed even in the pilot.

**Later answers (December 30, evening):** negatives stay general (no
per-choice negative fragments; slot-specific negatives get reviewed and
trimmed instead); choice lists do not filter by `compatibleStages`; the
pilot is Female `1_Alpha/4_Outfits` only; footwear waits for this audit.

**Footwear audit (Beacon, December 30).** Scanned every `data/art` piece,
2,931 `_base_sets`/`_sets` cards, the hero templates and 41,524 rendered
prompts:

| Finding | Evidence |
| --- | --- |
| Footwear pieces | 84 under `wardrobe/footwear` (`kind: legs_feet`); 129 `legs_feet` pieces in all |
| Wearing pieces that name footwear in their own text | 44 of 595 (for example "matching flat trainers", "matching open-toed high heels", "breeches tucked into the boots") |
| Wearing pieces that nest `{{FOOTWEAR}}` | 25 (101 cards); one also names heels and bare feet |
| Cards with wearing that names footwear **and** a separate `legs_feet` | 63 cards, 18 wearing pieces; the leggings card renders "matching flat trainers" and "Footwear: … canvas sneakers" |
| Cards with wearing but no `legs_feet` | 487; footwear comes only from the wearing text, or is absent |
| Rendered `Wearing` lines naming footwear | about 5,800 prompts ("bare feet" 3,574, heels 667, sandals 529, shoes 447, sneakers 276) |
| Footwear label spellings | `Footwear:`, `Legs & feet:` and `Legs and feet:`; tokens `{{LEGS_FEET}}` and `{{FOOTWEAR}}` |
| Wearing label spellings | `Wearing:`, `Wearing` (no colon), `Clothing:`, and `Result: she is wearing` |
| Pose wording in a footwear piece | `wardrobe/footwear/barefoot/barefoot-a-pose.json` ("planted flat on the floor, slightly apart with the toes pointing the same way as the hips"); 20 cards, 325 rendered prompts |
| Templates without a footwear line | `scene-minimal-human.txt` relies on the wearing text |

Beacon's recommendation, for user review:

1. Footwear lives only in its own slot: one label (`Footwear:`) and one
   token (`{{FOOTWEAR}}`, with `LEGS_FEET` kept as an alias until the
   templates are converted).
2. Each wearing piece may declare a default footwear piece. The generator
   fills `Footwear:` from the card, then from the outfit's default; the
   client's Footwear dropdown overrides it. This is the agreed "outfit
   default plus override".
3. Remove footwear words from the 44 wearing pieces and the `{{FOOTWEAR}}`
   nesting from the 25. Where the outfit names its footwear ("matching
   flat trainers"), move it into an existing or new footwear piece and set
   that piece as the outfit's default.
4. Garment text that only refers to footwear ("tucked into the boots") is
   a coupling question for the user, not an automatic strip.
5. Move the stance wording out of `barefoot-a-pose` into the pose (view)
   slot, and leave a plain bare-feet piece.
6. Settle the `Wearing:` and `Footwear:` labels for every template as part
   of PV7, and check them on Qwen21 before adopting them.

**Footwear decisions (user, December 30, evening):**

- The recommendation is approved, together with fixing tag drift while
  standardising: templates often lacked a tag, so its content was pushed
  into other `data/art` pieces to make them work.
- Footwear describes only the footwear. Foot placement belongs to the pose
  tags. A separate Legs slot can be added if needed.
- Garment text that refers to footwear is reworded neutrally (for example
  "breeches tucked into the footwear"), so any footwear choice fits.
- Labels: `Footwear:` and `Wearing:` everywhere, checked on Qwen21 first.

**Pose, view, gaze and expression audit (Beacon, December 30).** Same
sources as the footwear audit. Noise such as "sultry" hair, "standing
stones" and "lean legs" was checked by hand and excluded.

| Finding | Evidence |
| --- | --- |
| Pieces | 49 `view` (34 body, 9 head, and 6 in `studio/gesture` that are mislabelled `kind: view`), 103 `motion` (46 generic, 57 theme), 8 `pose`, 7 `gaze`, 67 `expression` (33 generic, 19 theme, 15 hero) |
| Card slot use | 905 cards use `view` (702 with a `gaze`), 988 use `pose` (300 with an `expression`); `gesture` appears once |
| Two template families | Alpha, edit and study templates use `{{VIEW}}`; wardrobe, scene and motion templates use `{{POSE}}` |
| Label drift | `Pose: {{VIEW}}` (9), bare `{{VIEW}}` (5), `Pose: {{POSE}}` (3), bare `{{POSE}}` (9), `Expression:` with and without a full stop |
| Missing slots | Only 4 templates have a `Gaze:` line and 10 an `Expression:` line; wardrobe and scene templates have neither, so gaze and expression ride inside the motion text that fills `{{POSE}}` |
| Motions embed defaults | Motion pieces carry `defaultGaze` and `defaultExpression` and join them into one `Pose:` string (combined-tags survey item 1) |
| View pieces carry a pseudo-label and an edit instruction | `standing-a-pose-legacy-female.json` starts "Standing A-pose:" and ends "(replace the source photo's pose, head tilt and body angle entirely)"; 1,456 rendered lines |
| Static pose text in templates | `pose-view-human.txt` ("Standing A-pose, the same stance as the incoming image…", 345 prompts) and `alpha-reference-human.txt`'s variant line combine fixed pose text with `{{VIEW}}` |
| Fixed gaze | `pose-female-human.txt`, `pose-male-human.txt` and two experiments fix "looking straight at the camera" in an `Eyes:` line |
| Stance inside wearing | `barefoot-a-pose` nested through `{{FOOTWEAR}}` puts "bare feet planted flat on the floor…" into 973 `Wearing:` lines |
| Pose-coupled pieces in other slots | `edits/deluxe/outfit-seated*.json` and `outfit-reclining.json` ("for the selected seated pose", 138 prompts); `studio/shots/seated-three-quarter.json` ("framed from the knees up while she sits", 184 prompts, also female-only wording) |
| Scene beat lines | Curated scene lines carry gaze, expression and pose together ("glancing back with an excited smile…"); the 28 backstage `effects` literals are the same pattern |

Beacon's recommendation, for user review:

1. Use one rule for every slot: **a piece may declare defaults for
   other slots, but never embeds their text.** A motion declares its
   default gaze and expression the way an outfit declares its default
   footwear. The generator renders each one on its own labelled line, and
   the client can override each.
2. Every pose-family template gets `Pose:`, `Gaze:` and `Expression:`
   lines. Each needs a Qwen21 check before the change is adopted.
3. View pieces drop their "Standing A-pose:" pseudo-label. The "replace
   the source photo's pose" instruction moves into the edit task.
   Templates drop static pose text and the fixed "looking straight at the
   camera" line in favour of the Pose and Gaze slots.
4. Fix the 6 gesture pieces to `kind: gesture`.
5. Reword pose-coupled pieces neutrally, for example "for the selected
   pose" and a framing without "while she sits". Where wording must match
   a pose, the piece locks that pose.
6. Curated scene beat lines stay as written and lock their pose, gaze
   and expression slots. This joins the protected-slots open topic
   ([AT29](2026-12-10-art-open-topics.md#branch-close-transfers-december-30)).

**Template slot rule (user, December 30, evening):** optional `?` lines
now exist, which they did not when content was pushed into other
`data/art` pieces. So every template can always carry each standard slot
line (for example `?Footwear:`). When neither the card nor the GUI
supplies a value, the line renders nothing and the model follows the
incoming image. This makes it easy to see what each template can accept.
Beacon's next audits: a template slot-coverage matrix (which standard
slot lines each template has) and the `Figure:` contents and drift.

**Pose-family decisions (user, December 30, evening):**

- The "defaults, never embedded text" rule is approved, with **default
  coupling** as its core: a motion references a default expression (and
  gaze), so picking that motion brings them along; an outfit references a
  default footwear (a swimsuit defaults to heels, bare feet or flip-flops
  by type). Every coupled value still renders on its own standard line,
  and the `data/art` card or the GUI can override it.
- When `data/art` is re-evaluated, outfits with no footwear today get a
  default footwear reference where one makes sense.
- One Pose dropdown: studio views and motions are both choices, with the
  list curated per workflow.
- Curated scene beat lines stay as written and lock their slots.

**Further audits (Beacon, December 30; 38 hero templates, 41,524 rendered
prompts, `gen_prompt.py`):**

1. **Template slot coverage.** The 38 hero templates use about 90 distinct
   tokens. Standard slots are missing unevenly: wardrobe and scene
   templates have no `Gaze`, `Expression`, `Lighting` or `Camera` line,
   and 6 templates (`hair-preserve`, `layer-preserve`, `final`, `polish`,
   `firered-prime-face-lock`, `hair-human`) have almost no slot lines.
   Unlabelled slot tokens: `{{PHOTO_STYLE}}` (11), `{{EFFECTS}}` (8),
   `{{MAKEUP_LINE}}` (7, which carries its own `Makeup:` label),
   `{{FACE_STYLE}}` (4), bare `{{POSE}}`/`{{VIEW}}` (16) and
   `Wearing {{WEARING}}` without a colon (10). Proposal: one canonical
   template skeleton listing every standard slot as an optional `?Label:`
   line, so what a template accepts can be read at a glance.
2. **Reused labels for different slots.** `Hair:` is used for the key-detail
   hair colour and again for the hairstyle (17,705 prompts). `Eyes:` is
   used for the key-detail iris colour and again for the gaze line or the
   eye effect (33,315 prompts). A swappable slot needs a unique label, for
   example `Hair colour:` and `Hairstyle:`, or `Eye colour:`, `Gaze:` and
   `Eye effect:`. Each needs a Qwen21 check.
3. **Figure.** `tokens_for` builds `FIGURE` from the physique fields, minus
   any field promoted to the critical-details block (`keyDetails`), so its
   content varies per card. `FIGURE_FRAME` also drops the bust. The field
   list is chosen by whether the physique has a `bust` field, not by an
   explicit sex. Rendered as `Figure:` in 1,826 prompts and as `Body:` in
   20,150 (the `body` slot is `{{FIGURE_FRAME}}` or `{{FIGURE}}`). Bust
   appears as a key-detail line, a `Bust:` slot and, in scenes, inside a
   "Fit the outfit closely to the body…" paragraph that re-describes bust
   shaping. Proposal: render each physique field on its own standard line
   (as agreed for Figure), keyed by an explicit field list rather than
   the bust test, with one rule for key-detail promotion.
4. **Background family.** Eight labels: `Background` (34,494 lines),
   `Setting` (4,873), `Environment` (3,579), `Location` (1,299), `Scene`
   and `World` (956 each), `Background and lighting` (862) and `Studio
   backdrop` (534). Scenes use pairs: `Environment` + `Setting`,
   `Location` + `Setting`, `Scene` + `World`. One line is the place; the
   other is the world or realm style. Proposal: two standard slots,
   `Background:` (the place) and `Setting:` (the world style), with
   `Lighting:` kept separate. This retires `Background and lighting`.
5. **Hair and face joins.** `HAIR_ESTABLISH`, `ALPHA_HAIR` and
   `HAIR_POLICY` combine colour, highlights, style and breeze, plus
   "(fully replace the source photo's hairstyle)". `MAKEUP_LINE` and
   `FACE_STYLE` are prebuilt lines that include their own label.
   Proposal: hairstyle, breeze and makeup become their own labelled
   slots, and the replace-the-source instructions move to the edit task.
6. **Conditional prose.** The `ALPHA_*` tokens are sentences chosen by
   whether a view, background or lighting was set (for example "adopt the
   selected pose" versus "preserve the incoming pose"). If the client
   swaps a value into a slot that was empty when the workflow was
   generated, these sentences contradict it. Rule: a swappable slot must
   be filled at generation time (a default), or the dependent sentence
   must render client-side.
7. **Palette tokens.** Pieces embed `{{PRIMARY}}` (671 pieces), `METAL`
   (557), `ACCENT_SOFT` (391), `MAGIC` (205) and `GEM` (166), plus lip,
   eye-shadow, lash, blush and brow tokens. Missing hero values fall back
   to values derived from the accent colour. The client token map must
   carry the resolved values, fallbacks included, and the one-level
   nesting (`{{FOOTWEAR}}` inside wearing, `{{PRIMARY}}` inside footwear).
   Card-level string fields also become tokens automatically, through the
   loop over card keys in `gen_prompt.py`.

### Tasks

- [ ] **P1 ai+you** PV7 Shared slot vocabulary, ahead of PV1.
  - One table names each swappable slot: its token, its single label, and
    which choice kind feeds it.
  - Decide the pose, view and expression boundary.
  - List the templates that need a labelled line, and which omissions are
    deliberate.
  - Flag each combined tag that a swappable slot would touch, with its
    rendered text, and discuss each one with the user before splitting it.
  - Propose moving the pose, gaze and expression wording found in other
    slots (the survey's item 6) for user review.
  - Unwind joined tags slot by slot, as each slot becomes swappable, and
    check the result against the rendered prompts from before.
  - Check each proposed label and tag form on Qwen21 before standardising
    on it.
  - Propose it in the
    [runtime-choice design](../design/art-base-sets.md#prompt-realization-and-runtime-choice-prototype-december-22)
    for user review, then align the templates and the BS1 `poses.json`
    suffixes to it.

  **Gate:** user review of the table.
- [ ] **P2 ai+you** PV8 Wardrobe choices after PV1.
  - Collapse `4_Outfits` into its recipes with a curated wardrobe choice
    list: base-set directories plus set additions.
  - Keep the fully expanded output identical, and keep signature and
    character outfits pre-generated.
- [ ] **P2 either** PV9 One home per hard-coded vocabulary, after SC13
  closes.
  - Filename presets and tokens: one source shared by `naming.py`,
    `v2_workflows.py` and `compose.js`.
  - Stage words and loader/saver node types: one source each.
  - Coordinate with Harbor, who owns the node code.

## User source (verbatim, December 24)

<!-- markdownlint-disable MD013 -->

``````text
As a side note - I am makeing some updates to data/art files as I am running prompts with Beacon and realizing that some tweaks are needed to add some high heels and I also adjusted some other art files for some of the custom prompts as well.  I'll probably be making a lot of changes to art files as I am not going to focus on being able to get the prompting right in parallel with new templates and also preparing for the V3 approach to bring poses, backgrounds, camera and other aspects into custom nodes that will inject those things into the prompts at runtime within comyfui and a) reduce the number of prompts needed in general and also allow me to choose different background phrases and such which I think can also reduce things in 0_Edit as well as other "static" areas - like being able to select scenes, themes and other things from within the gui - which all of that will support a CLI that can do the same and call the comfyui API (if/when we decide on our own GUI) - but the flexibility that comfyui offers might just be enough since I can now do batches within comfyui for a workflow, the only thing I can't really do is run a bunch of workflows for a single charcter at once - but maybe we learn how do that with a comfyui app or we think of an inventive way to do that in a single workflow by running a series of scenes, wardrobes, etc.. if we have them all as .json files that the gui can read at runtime - it could essentially do what the cli generator is doing to create them from the art scene, but handle it all at runtime if it has access to all the data/art files to read, which in theory could read from a "published and shared" directory.  Just more things to think about and add/update the V3 plans as well as our template plans.  It's really a combination of things in parallel that will lead me to a point where the number of pre-generated workflows will be much less and it's more dynamic.
``````

``````text
As you add the items about V3 - add your own commentary about ideas or how they might be implemented so that the custom code in comfyi could essentially run - since we can traverse and find the sisters/angels/model/people by category, we can in theory traverse _set directory and find the workflows, which indicate which template to use and how to render it all.  It'll take more thought since I don't want a single one, I would want a series of pre-generated workflows that include the {{tags}} in them so that we could use the data/art and substitute the right things at runtime.  It's all ideas and probably multiple ways, but I need to sort that out.
``````

<!-- markdownlint-enable MD013 -->

## User source (verbatim, December 30)

The consistency request and the answers behind the December 30
decisions above.

<!-- markdownlint-disable MD013 -->

``````text
So - the big question I have is whether or not any of the data/art documents and out early ideation work may need more adjustments or re-alignments with things we leared in building out the ST panels in comfyui and and how those are working.  There are likely some mis-matches in what we envisioned prior to that work that we'll need to adjust and one key aspect is that we're looking to get a consistent approach to how the generator works along with how the comfy panels and custom nodes are working.  Like if the generator uses a set of poses for pre-generated workflows with full poses, the same list of poses available in data/art need to be available in the comfy ui "drop downs" to select poses.  That's just one example.  That may mean that some of our data/art needs clean-up if poses are spread all over the place and the templates don't have a Pose: item in it that they should.  So that's sort of the background analysis, deep discovery and planning we can work through in parallel with work Harbor is doing on some of the custom nodes and panels now and making sure that how the prefix works in the ui is same logic as how the pre-filled prefix was updated by the generator.  Just one example of the strong need for consistency.   There may also be other places where we're hard-coding different things like the list of engines in multiple places.  Those are all critical findings if we see those sorts of mis-matches and mis-alignments.  The goal of the work is ultimately to support both a) pre-generated workflows that are fully populated with all tags expanded and b) partially filled in pre-generated workflows where some tags are either left unpopulated or populated in a way that the client can easily swap out a "Pose:", "Background", "Lighting:", "Expression:", "Wearing:" or other items in the client - but it's based on the values we'd want to define as available in a "_set" or "_base_set".  So, instead of having to create things like we did with _base_set/female/1_Alpha/4_Outfits and have all those duplicated or present there - we'd come up with a mechanism where we could make a single 4_Outfits workflow and then the client could choose which outfit in the client from a .json file we published to the client - but it would come from the list of wardrobes either in the _set, _base_set or even if we just point to a directory like data/art/wardrobe and want to make those available.  The single workflow would core things in the workflow and maybe it's fully populated with one example and we can easily replace items at runtime from the client.  Does this all make sense and ask me questions if you don't understand or when you find gaps that need reconciliattion.  My thought now might be different than my thoughts or ideas from a few weeks back as I learned new things as we build the panels.
``````

``````text
Pose versus view: This might be a case where we want to standardize on what we call things in the templates and get to a single approach that makes sense for both.  Sometimes we consolidated things in the template either merging tags into a new tag that does more than just a Pose:  Because sometimes the expression is separate from a pose and sometimes the Pose included both.  So that's more discussion - but the goal is to keep selections simple, but separate in the client - so maybe both Pose and Expression are drop-downs and we don't want them to conflict.  The problem is that not all templates support all tags and they are not all consistent.  Sometimes on purpose, sometimes it might be due to drift over time and solving gaps or problems with one-offs that were faster than refactoring and consistency.
``````

``````text
Choice sources: I think we need all-of-the-above, but we also need managing the data/art simple - because the list of selections can be quite long if we pull from the entire suite of data/art and the concept of a _set or _base_set was that we were curating and picking which pieces of data/art were pre-genreating workflows and that was how things were restricted.  But with a more dynamic approach we still need a simple and easy way to define just how much of the entire data/art is available to the client.  So maybe within a _set we can reference some sub-directories under the entire wardrobe - like just offering dresses and gowns within the female base_set and in the _set we add bikini references.  So we'd just need to sort this out.  But maybe something more simple like expressions, motions are more "global" type items that come from the catalog and are always there.  So all concepts need to be sorted out.
``````

``````text
Naming: Harbor is working on the rules to get things all consistent, but the goal would be that the poses do become the variant and the other parts of the path are broken out properly in the prefix node.  So this will need to re-visiting once he sorts out his complications we're finding with gaps.
``````

``````text
Scope: Record the finding, but I want to tackle the Poses first and then Wardrobes and other areas where we've "blown out" the number of workflows.  Then we can tackle other things like Background, Environment, etc... but in cases like scenes - I expect to have more pre-genreated workflows so that I don't always have to "re-pick" all the options and the pre-generated ones are already curated from the generator.  But maybe they still allow me to override the pose, wardrobe, etc... in each one - but by default we'd just use what already is selected in that workflow.  Basically that applies to all levels where we would have a default workflow that is fully runnable by the native "run" of a workflow, but if we use the ST Queue or Queue Folder node we can choose the different options.  Hope that also make sense.
``````

``````text
Other: Ultimately, I think many, many things will be swappable after we prove a few - but the ones that offer most flexibility in the gui or reduce the vast number of pre-generated workflows in the lower stages are the targets.  Having a combination of pre-generated workflows with all the choices built in for repetative (low phases) or curated (scenes or character specific wardrobes and outfits) is important since many of those signature wardrobes and such will stay - and maybe this also indicates that in some cases, a workflow is "protected" and not swappable (that's just another concept to put into a definition of the data/art for key things) -- or it requires some other convention to specify which pieces are swappable and which are not.  That may complicate things - so for now we'll just leave any thing we consider swappable as public in all pre-generated workflows and have that as an open topic to discuss later IF we need to.  Maybe I won't care by the time I see it all working or maybe I do care.
``````

``````text
Figure: is not a Pose:  It's just the concatenation of the Body, Hair, and other items in the art - so don't confuse Figure with a Pose in the analysis.  View, that's a different story.  So just make sure we don't have content in the analysis that isn't verified by reading the prompts output where there may be questions on what goes into that.  At least to my knowledge Figure: never includes a specific pose, gesture or expression.
``````

``````text
I agree that sometimes we have tags {{POSE}} or any tag without a static "Pose:" in front of it - and that was also due to drift or hacking away at templates and some older and some newer.  I don't know for sure which one works best with Qwen21 as that will be the new standard and the templates and art files were tuned for older Qwen and I have found that we definitely need to make adjustments in the templates as well as art in certain cases.  But consistency is still a priority at the end outcome and being able to have certain tags as swappable is also important - but the flexible nature of things in the generator to concatenate various items into a single {{TAG}} in a template might come back to bite us when it comes to things being swappable - so we'll need to uncover those and discuss them when we see them in templates.
``````

``````text
Let's continue the deep analysis to uncover the areas where things are combined based on the current logic like Figure: and maybe there is a path to resolution that in the output including the standard "Body:", "Hair:" etc... it actually expands them into the various items instead of one long concatenated string.  Then those items could potentially be avaiable as things to swap out?  Just a thought that might be one path to resolution.
``````

``````text
Combined-tag answers: Motion: I like option 1 - but that does need testing to make sure we don't complicate the underlying art for a scene, but it does get to more standard approach.  Figure: We should split into standard tags we already have and some will be swappable, but we need to figure out which ones as we go.  Palette: client-map.  Leaks: ai.  Notes: Good progress on planning
``````

``````text
One other option is we unwind some or all of the concatenation and we fix all the templates and all the data/art to always have a single and consistent use of the TAGS and art - but that feels like a larger task to undergo - but if it's necessary for a swappable tag - then maybe we do just that.  It would reduce the complexity in the generator and simplify the enumeration of tags - but may tease out some other gaps in the process.  That said, sometimes the combined string was useful in the past, so that's why it existed as a short-cut to make older templates "work" without changing the templates.
``````

``````text
Pilot form answers: footwear=both, view=Those would be handled by Poses and not outfit x choice - since those are all pre-wired poses.  So the outfit choice is separate from the pose choice which both are built into that single workflow, categories=tidy-folders, figureOverrides=Those items are beyond the poses - but yes, some of them are likely to be swappable - but when we get to a character, typically they are pre-defined for the character in their main .json so we might now want to swap - but general ones in Test like Female and Male and even Sarazin and Nizaras should be more flexible as those are truly places to test things on different incoming characters., gazeLines=swappable, pilot=I am open to working on either outfits or poses - which ever is the least complicated to pilot this with and not make it overly complicated and prove the drop-down and swappable pieces., notes=Keep on digging and asking questions
``````

``````text
Footwear/negatives/stages/scope form answers: footwearLeak=I am not entire sure what makes the most sense and how many places where we bundle in footwear into an outfit vs. having the outfit just focus on the bodywear.  I guess, I am not sure the best way.  I'd want to understand just how many place specify footwear as a separte item vs. buried in their prompts so we can eliminate duplication and come up with the best approach.  You recommendation after the audit iwll be key., negatives=Nah - I think that the negative is mainly targeted at the general prompt.  If we have ones that are so specific - those negatives may need to be adjusted anyway as what I have found is the best focus is on most common negatives to avoid ALWAYS and it's rare that a negative impacts the final output., stages=drop, pilotScope=female-alpha
``````

``````text
Footwear decision form answers: approach=I approve the recommendation and we also need to address the drift in the tags as we standardize on it.  Footwear should just describe the footwear the other tags describe placement of feet.  If we need Legs separate we can do that as well.  There's a bunch of places where the templates didn't use all the tags and hence things were just thrown into other data art to get them to work, coupled=neutral, labels=footwear-wearing, next=pose-audit
``````

``````text
Once you're done with the audit, we can do Q&A and figure out what else to audit - many other things are a bit more consistent - but there may still be drift in Figure and how that all worked and what things it did and didn't include.  Again more template drift that should be fixed.  Just so we can we more consistent and it's easy to see what a template can and can't allow to be injected.  And now that we have the ? optional portion of tags (which we did not when certain other things were included in data/art) we can always include a footwear tag and if it's not provided in the art or picked in the gui - then it just doesn't show anything and it let's the model figure out what it wants to do based on the imcoming image
``````

``````text
Pose-family form answers: poseRule=I like that -but then need to make sure that if we want an expression in a motion (which is highly likely) we need to sort out how to combine them into a single art file - where a motion also references a default expression so that if you simply pick that motion it brings along the expression.  That sort of reference is what some of the outfits that need footwear should do as well.  That's the power of how the art is setup to allow those things to be defined and that way if you swap it, it swaps properly and we're always using the consistent tags, but we can couple things together by default.  Like having a swimsuit default to heels or a bare feet or flip-flops based on the type of swimsuit.  So keep that in mind in the recommendation when we're re-evaluating art and there might be places where outfits are missing footwear today and we'd want to specify a default that could be overridden in the data/art or the gui, viewVsMotion=one-dropdown, sceneBeats=lock, nextAudits=slot-matrix, figure, background, hair-face, palette
``````

<!-- markdownlint-enable MD013 -->
