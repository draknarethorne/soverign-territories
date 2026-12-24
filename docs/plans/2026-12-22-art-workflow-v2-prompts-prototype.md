# 2026-12-22: Workflow V2 runtime prompts prototype

**Status:** holding (workflow stream). **Gate:** the
[art base sets plan](2026-12-10-art-base-sets.md)'s
[Phase 1 exit](2026-12-10-art-base-sets.md#phase-1-rescope-and-exit-december-22),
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
| BS8a, BS8b, BS8d ([base-set plan](2026-12-10-art-base-sets.md#bs8-workflow-v2-naming-folder-queue-and-templates)) | BS8a, BS8b, BS8d | Unchanged |

## User source (verbatim, December 24)

<!-- markdownlint-disable MD013 -->

``````text
As a side note - I am makeing some updates to data/art files as I am running prompts with Beacon and realizing that some tweaks are needed to add some high heels and I also adjusted some other art files for some of the custom prompts as well.  I'll probably be making a lot of changes to art files as I am not going to focus on being able to get the prompting right in parallel with new templates and also preparing for the V3 approach to bring poses, backgrounds, camera and other aspects into custom nodes that will inject those things into the prompts at runtime within comyfui and a) reduce the number of prompts needed in general and also allow me to choose different background phrases and such which I think can also reduce things in 0_Edit as well as other "static" areas - like being able to select scenes, themes and other things from within the gui - which all of that will support a CLI that can do the same and call the comfyui API (if/when we decide on our own GUI) - but the flexibility that comfyui offers might just be enough since I can now do batches within comfyui for a workflow, the only thing I can't really do is run a bunch of workflows for a single charcter at once - but maybe we learn how do that with a comfyui app or we think of an inventive way to do that in a single workflow by running a series of scenes, wardrobes, etc.. if we have them all as .json files that the gui can read at runtime - it could essentially do what the cli generator is doing to create them from the art scene, but handle it all at runtime if it has access to all the data/art files to read, which in theory could read from a "published and shared" directory.  Just more things to think about and add/update the V3 plans as well as our template plans.  It's really a combination of things in parallel that will lead me to a point where the number of pre-generated workflows will be much less and it's more dynamic.
``````

<!-- markdownlint-enable MD013 -->
