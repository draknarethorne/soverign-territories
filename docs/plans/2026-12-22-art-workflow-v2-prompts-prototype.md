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
  (December 29). December 31 (user, recorded in Harbor's
  [SC17f](2026-12-30-st-comfyui-tools.md#sc17-template-versions)): Qwen21
  is V3's default engine, generated in the main folder; Qwen, when
  generated, becomes an ordinary engine like FireRed. The engine registry
  records the standard engine per version and drives the generator and
  the ST tabs ([design](../design/workflow-template-versions.md#v3-default-engine-qwen21)).
  Beacon: data and generator; Harbor (SC17f): registry readers, deploy and
  the ST tabs. January 1 (Beacon): generator path built. `make --version
  V3` (`v3_workflows.py`) builds each V3 standard-engine prompt by the
  deploy conversion plus the shared V3 rule, laid out as its `_V3`
  template, stamped `st_version` and `st_set`, with AT30 short names under
  `workflows/_v3/<set>/<Hero>/...` (keyed by path). Remaining: deploy of
  `_v3` (Harbor, SC17f), other stages once they have V3 templates.
- [ ] **P3 ai** PV6 V3 template gaps found by the ST Upgrade survey
  (December 30): text-to-image workflows (no V2 text template) and
  workflows with two image loaders are reported but not upgraded.

## Generator and ComfyUI consistency (December 30, Beacon)

A read-only discovery pass (December 30) compared the generator,
`data/art`, the templates, the ST nodes and panels, and the earlier V2
design. The evidence, the user's decisions so far and the open questions
are in the
[consistency analysis](../analysis/art-slots/2026-12-30-generator-comfyui-consistency.md).
The rules, slot table and template skeleton are proposed in the
[art prompt slots design](../design/art-prompt-slots.md) (draft for
review, December 30).

Direction so far (details and sources in the analysis):

- Swap by pre-rendered fragments; deployed workflows stay runnable with
  ComfyUI's own Run, and the ST tools only offer overrides.
- One standard label and token per slot; every template carries each
  standard slot as an optional `?Label:` line.
- A piece may declare defaults for other slots (a motion's expression, an
  outfit's footwear) but never embeds their text; each value renders on
  its own line and can be overridden.
- Unwind joined tags slot by slot as each becomes swappable: poses first,
  then wardrobe, then background and environment.
- Pilot: Female `1_Alpha/4_Outfits` with outfit and footwear choices.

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
    slots (the survey's item 6 in the
    [analysis](../analysis/art-slots/2026-12-30-generator-comfyui-consistency.md#combined-tags-survey-december-30-beacon))
    for user review.
  - Unwind joined tags slot by slot, as each slot becomes swappable, and
    check the result against the rendered prompts from before.
  - Runtime record (Harbor's review C1 and C3, December 31; fits this
    design, pending user review): the generator writes the default
    choices into `workflow.extra.st_choices` and the client updates them
    on a swap, so a plain Run names the variant too; each slot's span is
    recorded outside the prompt text, so unlabelled Qwen21 forms and
    compose's per-engine rewrites keep working. Choice lists are
    published like `st-engine-choices.json`, with a drift test. Open:
    which slot names `{variant}` when two are swapped
    (Q-095bbee8af3a-1).
  - Hand-made and moved prompts (user, December 31): the user's older
    ComfyUI workflows, and generated ones whose lines were moved by hand,
    must be adaptable. A read-only scan of the 247 `workflows/_custom`
    workflows found labelled lines in 246 (Background 129, Pose 120,
    Lighting 114, Wearing 110, Expression 46, Footwear 3). The
    direction (user, December 31): the workflow keeps one complete,
    runnable prompt in an ST Prompt node; an ST Prompt Swap node (toggle,
    one `Use current` choice per slot, a free-text override) passes it
    through unchanged unless a swap is chosen, like the Ideogram and
    SenseNova rewrite switches. Slots are found by label line at run time;
    one shared Python module serves the generator, the node and the panels
    (through a server route); the panels set the node's widgets per job and
    show the union of slots across selected workflows. Details in the
    [slots design](../design/art-prompt-slots.md#runtime-swap-nodes-proposal-december-31).
  - [ ] Swap POC (user, December 31): before building it into the nodes,
    show the user a worked example offline (generation into `tmp`, no
    deploy): the pilot workflow with ST Prompt and ST Prompt Swap nodes,
    the published choice list, the prompt before and after one swap (and
    unchanged with nothing chosen), and the label scan of `_custom` per
    file. **Gate:** user and Harbor agree the
    storage approach.
  - [ ] Token and `data/art` audit (user, December 31): one shared
    compiler for generation and panel runs; registry canonical and alias
    tokens per slot; one `data/art` home per slot. Evidence table and
    per-row decisions in
    [the slot design](../design/art-prompt-slots.md#token-aliases-and-the-hero-and-dataart-audit-user-december-31).
    **Gate:** user approves each alias, merge or keep-separate row before
    keys move.
  - Check each proposed label and tag form on Qwen21 before standardising
    on it. Whether labels, sentence openers or paragraphs suit Qwen21 is
    part of PV2 and waits for renders (see the design's "Labels are a
    rendering choice").
  - Done December 30 (draft): the slot table, labels, default coupling
    and template skeleton are in the
    [art prompt slots design](../design/art-prompt-slots.md), linked from
    the runtime-choice design. Next: user review, then align the templates
    and the BS1 `poses.json` suffixes to it.

  **Gate:** user review of the table.
- [ ] **P1 ai+you** PV10 Template refresh against the
  [slot design](../design/art-prompt-slots.md), from the
  [per-template audit](../analysis/art-slots/2026-12-30-generator-comfyui-consistency.md#template-by-template-audit-beacon-december-30-night)
  (49 templates read, December 30).
  - User decisions (December 30, late night): every merge approved
    (female and male copies, the wardrobe pair, the complete-scene family,
    the bare-base pair, and `bare-preserve-prime` into `bare`); archive
    the three unused templates; move the FireRed face-lock paragraph out
    of `_templates`.
  - Move fixed descriptive text into pieces (approved): photography (nine
    wordings), gaze, stance, preserve sentences, breeze and framing, and
    the dragon background and lighting.
  - Templates declare their key-detail defaults and default pieces in a
    header block inside the `.txt`; remove the file-name tables from
    `gen_prompt.py`.
  - Rename templates whose names no longer fit their scope after a merge,
    and any poorly named template even if untouched otherwise (user,
    December 30, late night). Propose the list first; card `template`
    paths, the generator's file-name tables and tests move with it.
  - Work in small chunks, low-impact first. Regenerate prompts locally
    and compare before and after; expect differences only where a
    decision changes the text. Do not deploy. Coordinate the full
    regeneration with Harbor's renames (SC13 and generated file names) so
    the workspaces are rebuilt once.
  - Progress (Beacon, December 31, local regeneration only):
    - Done: three unused templates archived to
      `_templates/_archive/heroes/` (0 prompt changes); the male `bare`
      and `showcase-photo` copies merged into the shared templates (the
      generator's she-to-he pass gives identical bodies; only the Bare
      header sentence changed, now sex-neutral, 230 prompts); `armor`
      and `clothing` merged into `4_Wardrobe/wardrobe-human.txt` with
      optional `Back:` and `Holding` lines (7,487 prompts, header lines
      only, plus one fix below).
    - Fix found by the merge: the Danish Wizard and Danish Enchanter
      clothing cards set a `back` mantle that the old clothing template
      silently dropped; their prompts now include it.
    - Done: `bare-preserve-prime` merged into `bare`. The keep sentence
      and header purpose come from `_settings/phrases.json` `alphaBare`:
      "critical" when the card has a key-details block, "preserve" when
      it sets `keyDetails: []` (the five preserve cards). 115 prompts
      changed, header only (the two-line header became one line).
    - Done: `scene-with-companion` and `scene-glamour` merged into
      `5_Scenes/scene-complete-human.txt`: optional `Companion:` and
      `Jewelry:` lines, and the photography sentence now comes from
      `components.photo_style` (default
      `studio/photography/scene-full-body-85mm.json`; glamour cards set
      `scene-glamour-85mm.json`, which also carries the glamour
      negatives). 2,103 scene prompts changed in the header only; the 47
      glamour prompts also gain one blank line before `Jewelry:`.
    - Done: renamed `scene-with-outfit-human.txt` to
      `scene-complete-human.txt`, matching the documented complete and
      staged scene split (0 prompt changes; prompt names come from card
      paths).
    - Done: `scene-combat` merged into `scene-complete`. A
      `components.<slot>` value of `"off"` now empties any slot and its
      default; the 10 combat cards set `eye_effect: "off"`, and the
      template's eye-effect line is optional.
    - Open (user decision): `scene-minimal` stays separate. Merging it
      would add the figure negatives (the bust terms) to its 140 Angel
      Primes prompts, which never had them; it also needs
      `eye_effect: "off"`, because its modern scenes negate
      "glowing effects".
    - Next: the `bare-base` and
      `bare-neutral` pair also differ in the instruction sentence, the
      `Wearing` label and key-detail defaults (`ownBust` against `bust`
      and `legs`), so a byte-identical merge needs those to come from the
      wearing piece; Beacon will propose it rather than change the
      experiments' text.
    - Decisions for the user (Beacon, December 31):
      1. `scene-minimal`: merge it with the bust negatives added (140
         prompts gain them), or keep it separate?
      2. `bare-base`/`bare-neutral`: move their differing sentences into
         the wearing pieces so one template serves both?
      3. `pose-female`/`pose-male` drift beyond the pronoun: the female
         copy has the key-details block, an optional skin line, toenails,
         a lash and lip line and a "Critical details override the
         reference" sentence; the male copy has none of these. Align them
         to one template with optional lines, or keep both?
      4. Framing has several homes: `studio/framing` pieces (the
         `framing` slot), `edits/policies/framing-full-length.json`
         (defaulted into the `camera` slot), and fixed sentences in
         `scene-staged` and the `bare-*` experiments. Make the `framing`
         pieces the single home?
      5. Renames: Beacon renamed `scene-with-outfit` to `scene-complete`
         without proposing it first (`6bfde85734`; easy to revert).
         Further candidates: `pose-*` to `alpha-pose-*`; clarify
         `showcase` against `showcase-photo`.
      - Done (December 31): the FireRed Prime face lock was retired at the
        user's request (experiment finished, unused). The paragraph is
        archived under `_templates/_archive/heroes/1_Alpha/`;
        `engines.firered.primeFace`, its use in `comfy_workflows.py` and
        `compose.js`, and its tests were removed. FireRed Prime workflows
        change at the next deploy; generated prompts do not.

  **Gate:** prompt comparison per chunk; user review before deployment.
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
