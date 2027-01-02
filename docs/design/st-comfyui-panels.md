# ST ComfyUI panels: design

**Status:** as built (December 27–30, 2026), written down afterwards from the
[art candidate templates plan](../plans/_archive/completed/2026-12-22-art-candidate-templates.md)
(NT10–NT12 and the ST tab items) and the code. The plan holds the
build history and the user's decisions word for word; this document
describes the resulting design. Operating details for the filename node
are in its [README](../../tools/workflows/sovereign_territories_nodes/README.md); the
commands are in [workflows/README.md](../../workflows/README.md). The
field-free prefix node has its own
[design](st-filename-prefix.md) (SC13, built December 31).

## Why sidebars instead of a separate GUI

The [workflow runner skeleton](comfyui-workflow-runner.md) (December 8)
pictured a standalone local GUI over a CLI backbone. What was built is that
runner, split between:

- **the command line** (`bin\batch-queue.cmd`, `bin\deploy.cmd`,
  `bin\comfy-nodes.cmd` and the generator); and
- **sidebar tabs inside ComfyUI** (the ST custom-node extension).

The tabs run in the install's own browser page. They load a workflow into
the editor and queue it exactly as a hand run does, so subgraphs, custom
nodes, progress, previews and the image compare all work unchanged. No
conversion to ComfyUI's API format is needed. A standalone GUI stays a
fallback, to build only if ComfyUI's native limits are reached
(December 29, user).

## Principles

1. **One engine registry.** Engines are defined once, in
   `workflows/workspaces.json` `engines` (label, model-name parts,
   standard, folder, video, phases, workspaces). `bin\comfy-nodes.cmd`
   generates `sovereign_territories_nodes/web/engines.js` from it, and
   `source_naming.engine_registry` reads it for the generator. A test fails
   when the two drift apart. Adding an engine means an `engines` entry plus
   its `_templates` file.
2. **The browser queues; the server describes.** Jobs are built and queued
   in the browser (independent of the active tab: each job is built with its
   image already set). Python routes in the node provide read-only
   summaries (`/sovereign/jobs`, `/sovereign/running_workflow`) and
   hand-offs (`/sovereign/batch`, `/sovereign/upgrade`).
3. **Pre-generated where curated, composed otherwise.** If an installed
   workflow exists for the chosen engine it is used as it is. Otherwise the
   job is composed at queue time from the Qwen workflow and the install's
   `_templates` template for that engine (`compose.js`, mirroring the
   generator's `build_from_master` and V2 conversion, with a parity test).
   A source whose prompt or image cannot be read reliably is reported, never
   guessed.
4. **Every output names its engine and traces its input.** The filename
   prefix node fills `{engine}` and `{variant}`; the ST loader records the
   real input path, so any output can be followed back to the source photo
   through its PNG metadata. Since SC13 the node derives every value
   itself and no field needs filling in; see the
   [filename prefix design](st-filename-prefix.md).
5. **Preview first; protected folders stay protected.** Every tab previews
   jobs or writes before acting. Large batches (more than 500 jobs or
   8 hours) need a second confirmation. `_raw`, `_templates` and `_archive`
   are never rewritten, upgraded or pulled.
6. **Install-independent.** Tabs work from the install they run in (its
   workflows, inputs, outputs and `_templates`), so ST and push-only Viper
   installs share the same nodes and tabs.
7. **Switches for on/off; checkboxes for picks.** Every on/off setting is a
   switch, matching the toggles in the stock templates (Ideogram's magic
   prompt, SenseNova's turbo and self-correction). A node's `BOOLEAN` input
   has no `label_on`/`label_off`, so the frontend draws a switch rather than
   two buttons; the tooltip says what Off and On mean. Panels use
   `st_ui.toggleSwitch`. Lists where several items can be picked, such as the
   engines, stay checkboxes.

## Components

| Component | Files (`tools/workflows/sovereign_territories_nodes/`) | Role |
| --- | --- | --- |
| ST Queue tab | `web/single_queue_panel.js`, `web/single_queue.js`, `web/batch_queue.js`; CLI `tools/workflows/batch_queue.py`, route `batch.py` | One tab (SC11; ST Batch merged in December 31). **Workflows from**: the open workflow (unsaved edits included), workflows chosen across folders, or every workflow under chosen folders × input folders × engines (and templates), with a per-character cap, runs per image, a job count and a time estimate. Queues every job in one reused "ST Queue" editor tab. Choices survive switching sidebar tabs; the option is remembered by the browser. The CLI previews the same folder selection and, with `--apply`, posts the plan to the route for the open browser to claim (withdrawn after 60 s); `--yes` skips the panel's confirmation. |
| Shared queueing | `web/queue_common.js`, `web/st_ui.js` | Loading, image setting, queueing, the shared busy lock, the large-batch confirmation, the view framing, and shared header, marker, progress, switch and thumbnail widgets. |
| Composition | `web/compose.js`, `web/templates.js`, `web/engines.js` | Builds engine copies at queue time, injects `{engine}`/`{variant}` into hand-made prefixes, and lists `_templates` templates (`ST<n>_<Engine>_<Stage>[_V<k>]`; a non-V2 version becomes part of the engine name, for example `Qwen_V3`). |
| ST Jobs tab | `web/jobs_panel.js`, `web/jobs_view.js`; route `jobs.py` | Next up, running, last finished with thumbnails, batches, and timings by engine and by stage and engine. Estimates use only matching stage and engine timings (3+ jobs), never borrowed. A light summary from ComfyUI's `/api/jobs` is used before the route is loaded. A sidebar badge counts the queued jobs. |
| ST Live tab | follower in `web/queue_common.js`; route `/sovereign/running_workflow` (`__init__.py`) | Loads the newest finished job (with its outputs, compare and resolved prefix) into an "ST Live" editor tab. It follows only while an ST tab is open, so it never replaces a workflow being edited. ComfyUI sends progress events only to the queueing session, so "last finished" is the reliable view. |
| ST Upgrade tab | `web/upgrade_panel.js`, `web/upgrade.js`; route `upgrade.py` | Rebuilds older `_` workflows on the standard template, keeping the prompt, image and naming; text-to-image workflows convert in place. Accepts every older generation, always ([upgrade rule](workflow-template-versions.md#upgrading-older-workflows-always-supported)). Upgrades in place after a backup to `<install>/.sovereign/workflow-backups/<run>/`, moves other engines into `<folder>/<engine>/`, and optionally writes engine copies. |
| Folder Queue button | `web/folder_queue*.js` | The original node button: queues the loader's folder one image at a time (capped at 10 per character). Kept as the per-workflow quick run. On the shared job builder since December 31 (step 4): it runs ST Queue's loop (`runBatch`), image lister (`folderImages`) and single queueing pass (`exclusively`, so it and ST Queue never drive the active tab together, and ST Queue's Cancel stops it). It queues the open graph, so the workflow's own ST Adaptations choices, prefix fields and Run path stamp apply ([prompt slots](#prompt-slots-in-the-nodes-and-panels-phase-1a-poses)). |
| Filename prefix node | `naming.py`, `STFilenamePrefix` | Ten fields, of which only `group` is basic and normally the only one set; layouts such as `{group}/{category}/{character}/{stage}/{variant}/{engine}/{name}_{Engine}_{label}_{id}` (the default preset); a read-only resolved-values summary. Blank fields come from the workspace name, the queue-time path stamp and the model loaded ([filename prefix design](st-filename-prefix.md); SC13, built). |
| ST loader | `STLoadImage`, `folders.py` | Lists category and keeper subfolders and records the real input path for the trace. |

The installed engine choices (`st-engine-choices.json`, written by deploy
from `engineChoices`) decide which engines each stage offers and pre-ticks.
Qwen is pre-ticked everywhere; Qwen21 is pre-ticked for Sovereign Test's
`edit` stage.

## Known limits

- Every job is built in one reused editor tab, so after queueing the canvas
  shows only the last job. ST Live covers this.
- ComfyUI's history keeps about 200 jobs, and the server forgets it on
  restart. ST Jobs timings therefore cover only the current session.
  Longer-term timings come from output timestamps; see the
  [engine trials](../analysis/art-engines/README.md).
- New routes and node fields take effect only after a ComfyUI restart; the
  tabs detect an old server and say so instead of failing.
- Before SC13, ST Upgrade and deploy `convert` kept a hand-made
  workflow's naming as a literal Custom template with blank group, stage
  and label, so switching it to a preset failed until those were typed in.
  SC13 converts to the default preset with blank fields instead; workflows
  in installs not yet converted keep the old shape until SC13j/SC13k reach
  them.
- Older `_` workflow shapes (stock 2511 subgraph, flat
  `TextEncodeQwenImageEditPlus`, `CLIPTextEncode`) cannot be composed yet;
  they are reported.

## Next

- **ST Chain** sidebar: see the [chain design](st-chain.md).
- **Keeper picker**: an image selector in the ST tabs that saves a chosen
  output as a keeper and offers keepers as inputs (chain design).
- **Persistent job timings** (proposed, December 30, user): today a restart
  loses every timing, because ST Jobs reads ComfyUI's in-memory history.
  The node's server side could append each finished job (prompt ID, engine,
  stage, workflow, input, output, start, end, outcome and image size) to a
  log under the install's `.sovereign\` folder. ST Jobs estimates and the
  engine trials would then use real durations across restarts and machines
  instead of output timestamps.
- **One ST Queue tab** (proposed December 30, user; built December 31,
  SC11): ST Batch merged into ST Queue; see [below](#one-st-queue-tab).
- **Field-free prefix node** (decided December 30, user; built
  December 31, SC13): the default preset instead of Custom, blank advanced
  fields, the group from the set or the workspace name, stage, label and
  variant from a queue-time path stamp (`workflow.extra.st_source`) that
  every queue route writes, `{variant}` named in every preset, and one
  conversion rule shared by ST Upgrade and deploy. Rolling it out to the
  other installs waits for the user. See the
  [filename prefix design](st-filename-prefix.md).
- **V3 templates**: injectable poses, backgrounds and other pieces chosen
  at queue time; see [prompt and engine direction](art-prompt-engines.md).
- Polish and parking items stay in the plan.
- Tracking: the [ST ComfyUI tools plan](../plans/2026-12-30-st-comfyui-tools.md)
  (keepers SC1, chain SC2, timings SC3, polish SC7, ST Assets SC8, one ST
  Queue tab SC11, field-free prefix node SC13); V3 templates in the
  [V2 prompts prototype plan](../plans/2026-12-22-art-workflow-v2-prompts-prototype.md#transfers-from-the-candidate-templates-plan-december-30).

## One ST Queue tab

**Status:** proposed December 30, 2026 (user: "combine the ST Queue and
ST Batch tabs into ST Queue"); built December 31 (SC11): installed in
every ST and Viper install and checked in Sovereign Test's browser
(chosen workflows across two folders kept through a sidebar switch;
Preview for each option; nothing queued). The command-line hand-off is
covered by tests, not yet by a live `--apply`. The photo-in-the-open-
workflow choice and the floating run bar below are not built. Task: SC11
in the [ST ComfyUI tools plan](../plans/2026-12-30-st-comfyui-tools.md#tasks).

**As built.** The source interface below became pure functions in
`single_queue.js` rather than objects: `SOURCES` (the three options),
`choose` (picks per browsed folder; other folders' picks stay),
`sourceEngines` and `planJobs` (every option returns
`{jobs: [{engine, path, how, ...}], skipped}`, template jobs included),
and `folderJobs`, which the command-line batch uses too. The panel keeps
its choices in a module-level object, so `render()` restores them.
`batch_queue_panel.js` is deleted; `bin\comfy-nodes.cmd` removes an
installed copy (after a backup) through `RETIRED_NODE_FILES`, so ComfyUI
stops registering the old tab.

**Why.** The two tabs already share every control except the workflow
choice: input image folders, the per-character cap, runs per image,
engines, templates, Preview, Queue, Cancel, the follow controls and the
summary. Both build jobs with the same `queue_common.js` functions and
queue them one by one in a reused editor tab. ST Queue already chooses its
workflows with a drop-down offering two of the user's three selections:
the active workflow and workflows selected directly (today it lists one
folder at a time and the user ticks individual workflows in it). ST Batch's
folder selection becomes the third option. One sidebar means one place to
queue and one place to add future options.

**Layout** (top to bottom, unchanged order otherwise):

1. Input images (folders), images chosen, cap per character, runs per
   image. SC1 later replaces or extends this with picked images and
   keepers, once, for every source.
2. **Workflows from** (drop-down), the user's three selections:
   - *The open workflow*: the active workflow, today's ST Queue open mode
     (unsaved edits included). The panel follows the open tab by itself;
     there is no button to re-read it.
   - *Chosen workflows*: individual workflows selected directly, today's
     ST Queue folder mode. A folder list only helps find them; ticked
     workflows stay chosen when the user browses another folder, so one
     selection can span folders (today it is one folder at a time). A
     "Chosen" count and a clear button show the selection. Engine copies
     are still chosen below rather than ticked as separate files.
   - *Folders*: every workflow under the chosen folders, subfolders
     included, today's ST Batch (several folders at once).
   Only the chosen option's controls show. The last choice is remembered
   in the browser's local storage.
3. Engines: offered and pre-ticked as today. The open workflow and chosen
   workflows use `enginesFor` (the workflow's own engine is always
   offered); folders use `enginesUnder` and `preselectedUnder`. Ticks the user
   changed are kept while switching options, as each tab does today.
4. Templates, then Preview, Queue (the label says "Queue all" for the
   folders option), Cancel, follow controls and the summary.

**What stays the same.**

- Job building, composition, the image-to-job pairing, the large-batch
  confirmation and the shared busy lock (one queueing pass at a time).
- The command line. `bin\batch-queue.cmd --apply` keeps posting to
  `/sovereign/batch`; the `sovereign-batch` event listener moves into the
  merged extension's `setup()` (it never needed the panel open) and its
  jobs run as a folders selection. Messages that name "ST Batch"
  (`batch_queue.py`, `batch.py`, `bin\batch-queue.cmd`, `bin\help.cmd`)
  say "ST Queue".
- The editor tab jobs are built in is "ST Queue" for every option.
  `ST_TABS` keeps "ST Batch" for one release, so a scratch tab from
  before the merge is still recognised (as built, `SIDEBAR_IDS` names
  only ST Queue: the badge belongs to the one sidebar tab).

**Code shape.** `single_queue_panel.js` becomes the one panel. Each
option is a small source object with the same interface, so a fourth
option (keepers, a chain step, a saved selection) is one more entry:

```text
{ id, label, controls(element), engines(paths, choices) -> {shown, ticked},
  plan(paths, choices, engines, templates) -> {jobs, keys, skipped}, build(job) }
```

`batch_queue_panel.js` is reduced to the source object for the folders
option (and the command-line listener), then removed from the sidebar. The
selection logic stays in `batch_queue.js` and `single_queue.js`, so their
tests keep covering it; new tests check that every source yields the same
plan shape, that the command-line batch maps to the folders option, and
that chosen workflows survive browsing another folder.

**Run the open workflow on its own photo (proposed addition).** The user
(December 30): "if I pick the open workflow it can also just use the
selected photo - so works more like the standard "run" but it uses the
engines chosen instead of whatever template was open". With *The open
workflow* chosen, the input images gain one more choice, *The photo in
the open workflow*: the image already selected in its Load Image node,
so no image folder is needed. The jobs are then one per ticked engine
(times runs per image), built exactly like today's open-workflow jobs
(`withOwnEngine`, `composeFrom`, `composeWith`), so the open graph's own
engine is swapped for each chosen engine rather than queued as it was
opened. It is the standard Run, fanned out across engines.

A small **floating run bar** offers the same action without opening the
sidebar: next to (or adapted from) ComfyUI's own Run bar, with the engine
ticks, runs, and a "Run on engines" button, sharing the sidebar's engine
choices and busy lock. Whether it attaches to the frontend's action bar
or floats as its own draggable element is decided when building it (the
frontend's extension points for the action bar change between versions).
Being a view of the same open-workflow source, it adds no job logic.

**Alternatives considered.** Radio buttons or segmented buttons instead of
the drop-down show all three options at once and suit a narrow sidebar;
they are an easy swap because the options are data. Keeping two tabs was
rejected: every new option (SC1's picked images and keepers, future
chain hand-offs) would otherwise be built twice.

**Effect on other work.** SC1 (picked images and keepers) and SC7's
layout polish then touch one tab instead of two. ST Chain (SC2) stays its
own sidebar: it sequences stages, while ST Queue queues one selection.

## Prompt slots in the nodes and panels (Phase 1a poses)

**Status:** decided December 31, 2026 (user, question form; words in the
[SC15 source](../plans/2026-12-30-st-comfyui-tools.md#sc15-source-verbatim)).
This is the ComfyUI side of the
[runtime swap nodes](art-prompt-slots.md#runtime-swap-nodes-proposal-december-31);
the slot rules, registry and catalogues stay in that design. Phase 1a
proves it end to end for `Pose` only. The other slots follow in later
phases on the same nodes. Not built.

**Principle.** A workflow's own nodes describe one job and can queue that
workflow; the panels work across many workflows. Both build jobs with one
shared job builder (`queue_common.js`), so queueing a workflow from its
node or from ST Queue gives the same job: the same path stamp, swap
selections and naming. The user (December 31): "the panels operate more
globally across multiple workflows which has a use case, but running the
queue directly from each workflow is also easy for me."

### Nodes in a V3 template

| Node | Role |
| --- | --- |
| ST Prompt | The complete prompt as written (generated, hand-made or edited): positive and negative text. It is the only place the prompt is edited. Outputs `prompt` and `negative`. |
| ST Adaptations | The swap node (shown title; "swap" stays the word in code). Takes `prompt`. An **Adaptations** switch (off: "Use current prompt"), then one drop-down per option, that is per slot (default `Use current`; `None`, which empties the slot, only where the registry marks the slot `omittable`, so not for Pose in 1a), and a free-text `Label: value` override. The drop-down's saved values are choice ids, not shown names, so renaming a choice never breaks a saved workflow; shown names appear in the SC18 pop-up. Options sit in titled groups. The primary options stay visible (Pose first). The optional ones the user adds later sit behind "show advanced inputs", as on the prefix node. An advanced `set` field overrides the workflow's set stamp (`extra.st_set`, written by the generator; see [workflow stamps](#workflow-stamps)); blank and unstamped (curated or hand-made) offers the whole catalogue. Outputs `prompt` (swapped, then rendered for the engine), `variant` and a `summary` for a preview, then `negative` (last, so saved links keep their slots). **Negative line (Q-3747a11e71cd-12 (a)):** an optional linked `negative` input takes ST Prompt's negative. A catalogue choice may carry `negatives`; the generator writes them as the negative's first line (`", ".join(negatives) + ","`). With a choice picked, the first line is the current option's when it equals any published choice's line (spaces trimmed, no marker): it is replaced by the chosen line, or removed when the choice has none. Otherwise the chosen line is added first. Off, or `Use current`: the negative passes through byte for byte (`slot_negatives.py`). |
| Engine subgraph | Its prompt and negative become linked inputs, so they cannot be edited there. The negative is linked only when the engine uses one (an engine-registry flag). |
| ST Filename Prefix | Its `variant` takes the swap node's `variant`. Empty when nothing is swapped, so the SC13 path-stamp variant still applies. With one swapped slot the variant is that choice (for example the pose name); several slots wait on Q-095bbee8af3a-1. |
| ST Load Image | Unchanged. |
| ST Folder Queue | Kept as the per-workflow quick run, with its folder, cap and runs saved in the workflow. In V3 its button uses the shared job builder and the workflow's own swap selections (one choice per slot). Queueing several choices of a slot stays in ST Queue. The V2 button is frozen and works until V2 retires. |
| ST Resolved Prompt | A read-only display of the prompt the engine is given: ST Adaptations' `prompt`, with its `negative` below a `Negative:` header when the engine takes one. See [resolved prompt](#resolved-prompt). |

Two nodes rather than one, because the swap node grows with every slot.
The text node stays simple, and the swap node hides its optional slots
behind "show advanced inputs". Once the behaviour is settled, the nodes
can move into a subgraph, as the downloaded templates' nodes did.

**Rules.**

- **Exact pass-through.** With Adaptations off, or every slot at
  `Use current` and no override, swapping changes nothing; only the
  engine rendering below applies. Rendering always runs, Adaptations on
  or off, and is idempotent (a prompt already rendered for an engine is
  unchanged by a second pass).
- **Errors, never silent keeps.** A chosen choice that is no longer
  published, or a chosen slot whose line is missing from the prompt, stops
  the queue with a message naming the slot and value. The swap never
  appends a missing line. Override lines go through the same parser and
  give no variant.
- **Engine rendering at run time.** The per-engine prompt rewrites that
  `compose.js` applies at queue time today (for example FireRed's
  Background sentence) move into the swap node as
  render(swap(text), engine), through Beacon's shared slot module. The
  swap therefore always sees the labelled text. `compose.js` then only
  rewires: it copies the two nodes into an engine copy, links them to that
  engine's subgraph and drops the negative for an engine without one. A
  plain Run, ST Queue, the folder queue and the command-line batch take
  the same path.
- **The selections are the record.** They live in the swap node's
  widgets, so a saved workflow, an output's embedded workflow and a re-run
  show what was swapped. Each workflow can be saved with its own default
  selections.
- **Selections travel with every engine.** An engine copy built at queue
  time (Ideogram, Nova, FireRed and the others) carries ST Prompt and ST
  Adaptations with all their widgets: the text, toggle, slot selections,
  override and `set`. It never carries only the rendered prompt. The swap
  and that engine's rendering then run in the copy, so a slot chosen and
  saved in the Qwen workflow gives the same pose on every ticked engine.
  Panel selections apply to the queued jobs only; they do not change the
  saved workflow.
- **The JavaScript never parses prompts.** Drop-downs and pickers ask a
  server route which slots a prompt has; the choice lists are a published
  file like `st-engine-choices.json`.

### Resolved prompt

Added January 2, 2027 ([SC22](../plans/2026-12-30-st-comfyui-tools.md#tasks)).

- **What it shows.** The final prompt after the swap and the engine's
  rendering, as ST Resolved Filename shows the final filename. It sits on
  the main canvas below ST Resolved Filename. Its textarea is locked for
  typing; it is a widget so the workflow saves it. The widget's own
  `read_only` option is not used, because it also drops a loaded value.
- **Kept in the image.** The node is an output node that runs on every
  queue (`IS_CHANGED` is NaN) and before the save node. It writes its
  text into its own `widgets_values`, and into `widgets_values_named`
  when present (newer frontends load from it first), in the workflow the
  save node embeds (the `extra_pnginfo` every node shares), so a finished image
  opened in ComfyUI shows the prompt that made it. Only a top-level node
  is written, never one inside a subgraph.
- **One rule adds it.** The shared V3 rule (`link_prompt_nodes` in
  `prompt_link.py` and `prompt_link.js`) adds it or empties an existing
  one, and links it from ST Adaptations. So the template, generated
  workflows, ST Upgrade and queue-time engine copies all have it.
- **Known limit.** ST Resolved Filename is ComfyUI's Preview as Text,
  which does not save its text. A finished image therefore shows the
  filename field empty until it moves to the same kind of node.

### Node sizes and layout

- **Columns follow the data.** A V3 template reads left to right: input
  (Load Image, Folder Queue), prompt (ST Prompt, ST Adaptations, Get
  Image Size), engine and naming (the engine subgraph, ST Filename
  Prefix), output (Save Image, Resolved Filename, Resolved Prompt), compare. Notes sit to
  the left. Nodes in a column share a width, with the same gap between
  nodes and columns.
- **Sized to what shows.** Each node is as tall as what it shows, with
  no empty band. A node's minimum size leaves out advanced inputs while
  they are folded away (`Sovereign.NodeFit`, `web/node_fit.js`), so a
  loaded workflow keeps its saved size; showing them grows the node.
- **Text boxes by use.** The main prompt box gets the room; ST Prompt's
  negative box stays short (56 to 110 px). A box fed by a link shows no
  text, so it shrinks to its label on any node, and returns when
  unlinked.
- **Rare fields are advanced.** Inputs that are rarely changed, or that
  only override what the workflow already supplies, sit behind "Show
  advanced inputs": the prefix node's fallbacks and per-field overrides,
  and ST Adaptations' override, `set` and `engine`. Marking an input
  advanced never reorders the required inputs, so saved `widgets_values`
  still load.

### What the user sees: Adaptations

Decided December 31 (user; words in the
[SC15 source](../plans/2026-12-30-st-comfyui-tools.md#sc15-source-verbatim)).
"Slot" and "swap" are the words in code and design documents; the nodes
and panels never show them. Two names are shown, the same in the node,
the panel and user-facing docs: **Adaptations** is the switch, and each
thing that can change (Pose, Background, Outfit, Lighting) is an
**option**. What is picked for an option is a **choice** (Pose:
Kneeling). One option is one slot in code. The swap node is shown as
**ST Adaptations** (user, December 31). "Option" is a working word: the
groups and their names come from Beacon's slot registry and may rename
it.

**GUI reviewed as it is used.** The user judges the GUI by using it, so
each slice ends with a review of how the node and panel work in practice.
Where inline lists get crowded, a pop-up picker (like the Load Image
node's image picker) is preferred, in the node or the panel: the
pop-up gives room to choose, and the node or panel lists what is chosen
once it closes (SC18).

| Shown | Means |
| --- | --- |
| **Adaptations** (an on/off switch) | Choose what changes in this run: a pose, a background or any mix of options. The same switch is on the swap node and in ST Queue. The panel shows it with a count when on ("Adaptations: On (3 options)"). |
| **Use current prompt** (Adaptations off) | Queue the prompt as saved. The panel hides every option. Matches "Use open workflow". |
| Group titles, then each option by name | Options sit in titled groups, each option labelled by its own name (Pose). The groups and their options come from the slot registry (Beacon). |
| **Use workflow setting** (panel default per option) | Each workflow's own saved choice for that option. |
| **Use current** | The prompt's own text for that one option. |
| **(all poses)**, **(all backgrounds)** | Every choice the workflow's catalogue offers for that option, one job each, like "(all categories)" in Input Images. |

### Panels

- **ST Queue (after SC11)** gains an **Adaptations** switch and, when it
  is on, the options. Off ("Use current prompt") queues every
  prompt as saved and hides the options. For each option:
  `Use workflow setting` (the default), `Use current`, the `(all …)`
  choice, one choice or several (for example three poses in one batch). `Use workflow setting` queues each workflow with what its own
  swap node has saved, whether the generator preset it or the user set it
  by hand, so each workflow can run with different selections in one
  batch. `Use current` forces the prompt's own text (no swap) for that
  option in every job. Each extra choice multiplies the jobs,
  and the job count and the large-batch confirmation include it. With
  several workflows selected, it shows the union of their options with a
  count ("Pose: 7 of 12 workflows"). A choice goes to every job whose
  prompt has that option; the others run unchanged and are listed. The
  panel sets the swap node's widgets in each job, as it already sets the
  prefix node. Later (SC18), options with several choices open in a larger
  pop-up (in ST Queue and in the ST Adaptations node), and the panel lists what is chosen once it closes, so the
  choices are visible without Preview.
- **Panel state survives switching sidebars** (user, December 31):
  selections, ticked engines and expanded folders are kept when the user
  switches to another sidebar and back, so a run needs no re-expanding.
- **ST Upgrade** upgrades V2 to V3 in place. It inserts ST Prompt and ST
  Adaptations in front of the existing prompt, moving its text unchanged,
  and reports the slots it found first. Every older generation still
  upgrades
  ([upgrade rule](workflow-template-versions.md#upgrading-older-workflows-always-supported));
  how far back each V3 feature reaches is decided as the V3 work finds
  gaps. Deploy `convert` uses the same rule.
  As built (December 31, rule only): `web/v3_upgrade.js` `upgradeToV3`
  and its Python twin `tools/workflows/v3_upgrade.py` `upgrade_to_v3`
  (one fixture, `tests/v3_upgrade_cases.json`). They find the prompt
  instance (`prompt_instance`), move its text (named values first)
  into ST Prompt unchanged through `link_prompt_nodes`, leave ST
  Adaptations at its defaults, stamp `extra.st_version: "V3"` (keeping
  the other `extra` keys) and report the slots whose lines the text holds,
  from the published catalogue's keywords (legacy ones too), read with
  `slot_text`'s line rule (Python imports it; the JS copy is tested
  equal). A graph that
  already holds ST Prompt is left unchanged; one without a prompt
  subgraph is refused by name. The command line has it (December 31):
  `v2_workflows.py upgrade` / `copy` / `inplace` (and
  `bin\st-upgrade.cmd`) take `--version`, whose choices and default (the
  baseline) come from the `versions` record; V3 runs this rule after the
  V2 conversion or normalization and lists each prompt's options in the
  preview. A read-only preview on Sovereign Test's `_custom` lists 47 to
  upgrade, none refused. The ST Upgrade panel has the same choice
  ("Template version", from the active versions, default the baseline):
  V3 runs the rule on each rebuilt workflow with the published catalogue,
  shows the options in the row's reason, and lists a graph it cannot
  upgrade as a conflict. A V3 source stays V3 on any choice, as the
  rebuild carries its ST Prompt and ST Adaptations.
- **Version-aware readers** (as built, January 1, 2027). A workflow's
  version is its `extra.st_version` stamp (an unstamped graph holding an
  ST Prompt counts as V3), never its name or folder. The node server
  scans saved workflows (`workflow_versions.py`, cached by size and
  modification time) and serves `{path: version}` at
  `/sovereign/workflow_versions`; the panels merge it into the engine
  choices as `versions`, and the command-line batch reads the same scan.
  Engine: the engine folder, else the version's standard engine (V2
  Qwen, V3 Qwen21). So a V3 short name such as `Background.json` in the
  main folder runs Qwen21, its `qwen/` copy runs Qwen, and both are one
  choice. A non-baseline workflow whose short name has no stage word
  takes the stage from its stage folder (`0_Edit` is edit). Only
  baseline Qwen workflows compose other engines.

### Pop-up pickers and adaptation groups (January 1, 2027)

Harbor's proposal ([SC18 and SC21](../plans/2026-12-30-st-comfyui-tools.md#tasks)).
The user's direction: organize the adaptations into groups, on one node or a
series of nodes, whichever suits the GUI and panels best; and ST Queue is
getting complex, so pop-ups should replace inline selections. The user
agreed one node per group, optionally wrapped in a subgraph (below), and
on January 2 a first cut of one pop-up per option with line items
(below). The panel shape is an experiment the user will try and adapt.

**Why.** ST Queue stacks five Ctrl+click lists, two number boxes and the
Adaptations block in one narrow column, about 970 px tall with only Pose
(checked January 1). The slot table has about 15 options that can be
swapped now or later, so inline lists will not fit.

**Panel shape: one summary row per choice, pop-ups to choose.**

- ST Queue becomes a short column: **Images**, **Workflows**, **Engines**
  and **Adaptations**. Each row is a one-line summary with a **Choose…**
  button ("Images: 3 folders, at most 1 each (3 images)"). Below them are
  runs per image, a live job count and estimate, then Preview and Queue.
- **Choose…** opens a pop-up with room to work, like the Load Image
  node's image picker. It has a folder tree on the left, a checkbox list or
  thumbnail grid on the right, a filter box, All and None, then Done or
  Cancel. On Done, the row lists what is chosen.
  - **Images:** the folder tree with thumbnails. You can pick single
    images as well as whole folders, which is SC1's picked images.
  - **Workflows:** the folder tree with checkboxes, a V2 or V3 badge and
    an Adaptations badge. It replaces today's browse list, multi-select
    list and Chosen count.
  - **Engines:** the engine and template checkboxes.
  - **Adaptations:** a tile per group, and in it a row per option with
    its own pop-up (first cut, below). Each pop-up is a searchable list
    of that option's choices under the catalogue's labels
    (`label › name`), with the job count the picks multiply to.
  - **Preview:** a table of the jobs (workflow, image, engine, choices)
    instead of today's text list.
- Shared modules: `web/st_dialog.js` (open, close, focus, Esc and Enter)
  and `web/st_picker.js` (tree, list or grid, checkboxes and filter).
  The panel and the nodes both use them. Colours come from ComfyUI's
  theme variables. Switches stay for on/off settings and checkboxes for
  picks (principle 7). Panel state survives sidebar switches, as it does
  today.

**Adaptation groups: one node per group (recommended).** The adaptations
become a short chain of ST Adaptations nodes, one per group. Each passes
`prompt` to the next, and `negative` too. The groups are the `groups` of
Beacon's slot registry (`data/art/_settings/prompt-slots.json`, answering
Q-095bbee8af3a-18 on January 2). Against Harbor's draft, Figure became
**Pose**, and Body became **Figure**: `Figure:` is body, hair and other
appearance, never a pose (user).

| Group | Options |
| --- | --- |
| Pose | Pose, Expression, Gaze, Gesture |
| Wardrobe | Wearing, Footwear, Headwear, Jewelry, Arms, Back, Holding |
| Scene | Background, Setting, Lighting |
| Camera | Camera, Framing, Photography |
| Look | Hair, Hair colour, Makeup, Skin, Eye effect, Effects |
| Figure (test subjects only) | Build, Bust or chest, Legs |

- **Why a node per group.** Each group has its own switch and can use
  ComfyUI's bypass. A workflow holds only the groups that make sense for
  it; a cleanup workflow may hold only Pose. The nodes stay short. A
  new option adds a widget to one group's node, so saved
  `widgets_values` keep their order.
- **Order does not matter.** Each slot owns its own label line, so the
  order of the chain does not change the result. Each node swaps only its
  own choices' negative lines.
- **Variant.** Each node takes an optional `variant` and adds its picks
  in chain order; the last node feeds the prefix node. This settles
  Q-095bbee8af3a-1. The separator is `/`, one folder per pick, and the
  variant names the effective pick, including a default followed from
  another slot (Beacon, Q-095bbee8af3a-20).
- **On the node.** The drop-downs stay for a quick single pick, and they
  stay the saved values. Each option opens its own pop-up (first cut,
  below).
- **In ST Queue.** A tile per group, a row per option with its own
  pop-up, and each chosen thing on its own line (first cut, below).
- **Today's node.** `STAdaptations` (Pose only) becomes the Pose
  group. The 40 V3 workflows are regenerated, with no legacy alias (the
  user's December 31 rule).
- **Subgraph (the user's idea).** The group nodes can be wrapped in one
  ComfyUI subgraph that shows as a single "ST Adaptations" node at the
  top level, with the group drop-downs promoted to it. Each group node
  keeps its own focus inside. A saved workflow then holds the group nodes
  under `definitions.subgraphs`, not in its top-level `nodes`. So before
  a template uses a subgraph, every reader that finds the prompt nodes
  (`prompt_link.js` `promptNodes`, `applyVariant`, the stamps and the V3
  check) must look inside subgraphs too. The queued prompt is already
  flattened by ComfyUI, so the server side is unaffected.
- **Considered and not chosen:** one node with collapsible group
  sections. It would have one switch for everything, grow long, and its
  widget order would change with every slot added.

**Order of work.** Each step ends with the user's GUI review.

1. The shared dialog and picker modules, and the Adaptations pop-up in
   ST Queue. It works today with Pose.
2. The Workflows and Images pop-ups. Images brings SC1's single-image
   picks.
3. The Preview pop-up.
4. The group nodes, once Beacon's registry has the groups. Start with
   Pose (Pose, Expression, Gaze) and Scene (Background, Lighting).
   Beacon's registry also has Wardrobe (Wearing and Footwear), the
   user's next slice; a generated workflow gets a group node only when
   its prompt holds a line of that group (Q-095bbee8af3a-19).

**Step 1 as built (January 2, 2027).** Installed in Sovereign Test and
checked live; waiting for the user's review.

- `web/st_dialog.js` `openDialog`: title, scrolling body, footer text,
  Cancel and Done. Esc cancels. Ctrl+Enter, or Enter outside a text box,
  is Done. Tab stays inside the pop-up, and keys never reach ComfyUI's
  shortcuts.
- `web/st_picker.js` `checkList`: a filter box (every word must match
  the name, group or id), All and None for the items shown, a "Show only
  chosen" switch and a count. Items sit in columns under group headings.
  `filterItems` and `groupItems` are tested in `st_picker.test.mjs`.
- ST Queue's Adaptations row: the switch, **Choose…**, and below it a
  summary ("Pose: Kneeling, Running", "2 job(s) per workflow") and the
  "Only workflows with ST Adaptations" switch. The pop-up has one tab per
  group, from the catalogue's `slots[slot].group` (a label or
  `{id, label}`); until Beacon publishes groups, each option is its own
  tab. Each option has its setting as a segmented choice (Use workflow
  setting, Use current, all, Choose), and Choose shows the list. The
  footer gives the jobs per workflow, or warns when Choose has nothing
  chosen. Done writes the copy back and switches Adaptations on; Cancel
  discards it. `slotGroups` and `selectionSummary` are tested in
  `adaptation_jobs.test.mjs`.
- Checked live: Female/0_Edit with two poses chosen in the pop-up
  previewed 80 jobs (the 40 V3 workflows × 2), leaving out the 45
  workflows without ST Adaptations.

**First cut of the UX (January 2, 2027).** After trying step 1, the user
asked for one pop-up per selection rather than one for all adaptations,
and for what is chosen to show as line items under the selection
([plan record](../plans/2026-12-30-st-comfyui-tools.md#adaptation-groups-and-pop-ups)).
Agreed as the first cut, to try and adapt:

- **Same pop-up in nodes and panels (working rule, user, January 2).**
  Any complex selection, whether in a node or a panel, uses the shared
  pop-up (`st_dialog.js` and `st_picker.js`) rather than an inline
  multi-select list, so the same choice looks and works the same
  everywhere. Simple on/off settings stay switches, and short single
  choices stay drop-downs. The user keeps trying alternatives, so this
  can change.
- **One pop-up per thing you choose.** Each pop-up picks one thing:
  Pose, Background, Lighting and so on; and, in ST Queue, Images,
  Workflows, Engines and Templates. No pop-up mixes several options, so
  it has no tabs.
- **Line items under each selection.** Below its row, every chosen pose,
  image, folder or workflow is on its own line, with **×** to remove it.
  Use current and all are one line. The workflow's own setting shows no
  lines. The list scrolls past about eight lines.
- **ST Queue.** A tile per group with the group's name (Pose, Scene…).
  In it, each option is a row: its name, its setting ("Use workflow
  setting", "Chosen (3)") and **Choose…**, then its line items. The
  tile title is left out while a group holds only one option of the same
  name (today's Pose). The jobs-per-workflow line sits under the tiles.
- **Nodes: a node per group, a pop-up per option.** Each group node
  (Pose, Scene…) holds only its own options, so no node grows to hold
  every slot. Each option's drop-down stays the saved single value, and
  the same per-option pop-up opens from it for browsing (single pick on
  the node, several in ST Queue). A subgraph can still wrap the group
  nodes into one node at the top. How the pop-up opens from the node (a
  small button under the group, or clicking the value) is for the first
  group node to try.
- **Step 1 revised (built January 2).** `chooseSlot` opens one option's
  pop-up. `adaptationsControls` draws the group tiles, the option rows and
  the line items; `slotItems` (tested in `adaptation_jobs.test.mjs`)
  gives the lines. Checked live in Sovereign Test: three poses chosen
  gave three lines and "3 job(s) per workflow"; removing one gave two
  lines and "2 job(s) per workflow".
- **Second option: Lighting (built January 2).** To try the tiles with
  more than one option, the slot registry
  (`data/art/_settings/prompt-slots.json`) gains Lighting, in Beacon's
  Scene group, and `build_slot_choices.py` publishes the 12 studio lighting files
  (`data/art/studio/lighting`) as its choices. Each choice's line is the
  file's description, which is what the generator writes. ST Queue
  offers the swappable slots a job can apply (`panelSlots`: the node's
  widgets, plus `OVERRIDE_SLOTS`), so Lighting has its own tile, **Choose…** pop-up and line items. Until
  the Scene group node has a Lighting widget, a job applies the Lighting
  choice through ST Adaptations' `override` field
  (`Lighting: <text>`, `overrideWith`), which the running node already
  swaps. This needs no restart and no new workflows. A Lighting choice
  does not name a variant yet (overrides give none), so the output path
  follows the pose alone; the Scene node adds its `/` folder. Wearing
  and Footwear, also in the catalogue now, stay out of ST Queue until the
  Wardrobe node: their text holds colour tokens and Footwear follows the
  Wearing default, which the override route cannot do. Checked live: two poses and two lightings gave "4 job(s) per
  workflow" and 160 workflow jobs for the 40 V3 0_Edit workflows.
  Nothing was queued.
- **Next.** Step 2 gives Workflows, Images, Engines and Templates each a
  pop-up and line items, in the same shape. Step 4's first group node
  (Scene, taking Lighting from the override into a widget of its own)
  tests the node-side pop-up with more than one option.

### Phase 1a pose slice (Harbor's side)

The first V3 template is `ST2_Qwen21_Edit_V3` (Qwen21 is V3's default
engine, [SC17f](workflow-template-versions.md#v3-default-engine-qwen21)), a candidate against its V2
baseline under the
[template versions standard](workflow-template-versions.md). In order:

1. Contracts in one exchange. Harbor drafts the node JSON (class types,
   widget names and order, inputs and outputs). Beacon drafts the shared
   slot module API (a `Pose`-only stub) and a pose catalogue sample in its
   final format.
2. SC11 (one ST Queue tab), with panel state kept across sidebar
   switches.
3. ST Prompt and ST Adaptations with only `Pose` enabled, the variant
   link and engine rendering moved out of `compose.js`.
4. `compose.js` rewiring for engine copies, and the folder queue button on
   the shared job builder.
5. The ST Queue pose picker (single workflow and batch).
6. ST Upgrade and deploy `convert`, V2 to V3.
7. End to end with Beacon's generator: generated, curated and batch runs
   and pass-through with nothing chosen. Then the user renders, and the
   proven pose duplicates are retired in one set (Beacon's data; Harbor's
   deploy and status checks).

**Workflow-run nodes** (user, December 31: keep the folder queue node).
ST Folder Queue is the first of possibly several in-workflow nodes that
hold run settings (toggles, caps, presets) saved with the workflow. Each
is optional: without it the workflow runs as before. The panels honour
them through `Use workflow setting`, and every such node builds its jobs
with the shared job builder, never its own path.

**Open.** The variant with several swapped slots (Q-095bbee8af3a-1). Whether
the floating run bar (SC11) is still needed beside the folder queue node.
Which other workflow-run nodes V3 needs. How far back V3 upgrades reach.
The option groups and their final names (Beacon's slot registry).

### As built: ST Prompt and ST Adaptations

Slice step 3, 2026-12-31. Installed and checked in Sovereign Test with no renders:
the pose list shows `Action › Bow Draw and Aim`, and the
`_base_sets/female` set narrows 112 values to 31.

- **Modules.** `prompt_nodes.py` holds only the node classes.
  `adaptations.py` holds the pure swap, render and summary logic, tested
  outside ComfyUI. Beacon's `slot_registry.py`, `slot_text.py`,
  `slot_choices.py` and `engine_render.py` are copied unchanged from
  `tools/prompts/` by `comfy-nodes`. `web/adaptations.js` holds the pure
  picker logic and `web/adaptations_hook.js` registers it.
- **Published catalogue.** `comfy-nodes` and deploy write
  `user/default/st-slot-choices.json` from Beacon's `build()`. The route
  `/sovereign/slot_choices` serves it to the picker. Without it, the node
  offers only `Use current`, and a chosen choice stops with "run
  comfy-nodes --apply".
- **Widgets.** In order, the widgets are `adaptations` (BOOLEAN, drawn as
  a switch, off "Use current prompt", per principle 7) and `pose`. Advanced: `override`, `set` and
  `engine` (blank means the engine of the model the workflow loads). The
  saved values are choice ids. The picker narrows its list by `set` but
  always keeps the saved value. `VALIDATE_INPUTS` accepts any value, so an
  unpublished id is reported by name at run time.
- **Cache.** `stamp.js` gives ST Adaptations the same `st_key` as the
  prefix node (path stamp and model files), because it reads both through
  hidden inputs. Its `IS_CHANGED` adds the size and modification time of
  the published choices and engine rules, because the swap reads them at
  run time: a republished catalogue runs the swap again with the same
  picks.
- **Engine copies (slice step 4).** `web/prompt_link.js` is the one rule
  for putting the two nodes in front of an engine's prompt subgraph:
  - It refills them when the graph has them, or adds them otherwise.
  - It links the text to the swap node and the swap node to the
    subgraph's `prompt`. When the engine has a negative (`prompt_1`), the
    negative also goes through the swap node: ST Prompt's `negative` to
    ST Adaptations' optional `negative` input (after its widgets), and
    its fourth output, `negative`, to `prompt_1`. ST Adaptations swaps
    the pose's negative line there (Q-3747a11e71cd-12; wiring by Beacon,
    January 1, the node side by Harbor). For a positive-only engine both
    stay unlinked. An older swap node gains the input and output when
    it is refilled.
  - It links the swap node's `variant` to the prefix node's `variant`.
  - It empties the subgraph's linked prompt widgets.

  `compose.js` uses it for a V3 source instead of its queue-time
  rendering. Every widget travels with the nodes, except that a filled
  `engine` is cleared when the copy runs another engine.
  ST Upgrade and convert are to use the same module. The V3 generator uses
  its Python twin, `tools/workflows/prompt_link.py`
  (`link_prompt_nodes(wf, target, prompt, negative, swap)`, also
  `prompt_texts` and `swap_values`); the fixture
  `tests/prompt_link_cases.json` holds input and expected graphs that
  both languages must produce. The generator starts from a V3 template
  that has the nodes and refills them through it (Q-095bbee8af3a-13,
  agreed by Beacon December 31). A short `swap` list is padded with the
  defaults in both.
- **Shared rules, no stand-ins (refactored with Beacon, December 31).**
  1. The scene is read once: `tools/naming/scene_naming.scene_of(path,
     engine_words)` (Beacon; copied into the node package) and its JS twin
     `web/scene_naming.js` `sceneOf`. `render(text, rule, scene)` takes
     the scene (`tools/prompts/engine_render.py`, JS twin
     `web/engine_render.js`, idempotent). `compose.js` `enginePrompt`
     delegates to the twins, so the panels hold no copy of the rule. The
     fixture `tests/scene_render_cases.json` checks both languages.
  2. The catalogue publishes each group's label (`groups.<slot>` as
     `[{id, label}]`, display order). The picker shows the published
     label as `label › name`; a group without one shows its folder id.
- **ST Queue pose picker (slice step 5).** ST Queue has an Adaptations
  control after Templates (`web/adaptations_panel.js`): an on/off switch
  (off is "Use current prompt": jobs queue as saved) and, for each option,
  `Use workflow setting` (default), `Use current`, `(all poses)` or one or
  several picked choices from the published catalogue. The pure rules are
  in `web/adaptation_jobs.js` (`expandJobs`): each picked choice
  multiplies a job, keyed `<job> [Pose: <name>]`; a workflow without ST
  Adaptations is left out while **Only workflows with ST Adaptations** is
  on (the default, shown under the switch when Adaptations is on) and runs
  as saved when it is off. Either way Preview lists it. If that leaves no
  job, Preview and Queue say so instead of asking to queue 0 jobs. A job
  whose graph could not be built keeps one entry so
  queueing reports why. A chosen value turns the node's `adaptations`
  switch on in the queued copy only; the saved workflow is not changed.
  The command-line batch still queues as saved.

**Pose companions (decided December 31, user, with Beacon).** A pose
choice replaces three lines together: `Stance:` (the body angle, renamed
from `Body:` because 0_Edit prompts use `Body:` for the physique),
`Head:` and `Pose:`. `Gaze:` and `Expression:` stay as they are in 1a
(later options); the unlabelled editorial sentence and breeze stay, and
the checker reports them. The node still has one `pose` drop-down. Its
saved value is the choice id; the node's script shows the choice's name
in the drop-down and the SC18 pop-up.

Both Phase 1a contracts were agreed between Harbor and Beacon on December
31 (Beacon's answer to Q-095bbee8af3a-5); building starts when the user
confirms the 1a start.

### Workflow stamps

ST facts a workflow carries in `workflow.extra`, read through one pair of
modules: `tools/workflows/workflow_stamps.py` and its JS twin
`web/workflow_stamps.js`, kept equal by the fixture
`tests/workflow_stamps_cases.json` (agreed with Beacon,
Q-095bbee8af3a-15, December 31).

| Stamp | Written by | Read as |
| --- | --- | --- |
| `st_version` | Each master template carries its own (`"V3"`); the generator keeps the template's `extra` as it refills; ST Upgrade writes it as it adds the V3 nodes. | `workflow_version(wf, versions)`: the stamp, else `V3` when the graph holds ST Prompt, else the baseline. `standard_engine` gives that version's standard engine (`standardByVersion`, else the registry's standard). |
| `st_set` | The generator, for the set the workflow was generated from. | `workflow_set(wf)`: ST Adaptations' filled `set` widget (an override), else the stamp, else blank (the whole catalogue). The node's picker and ST Queue's `(all poses)` use it. |

The engine's prompt subgraph instance is found by the one rule
`prompt_instance(wf)` in `prompt_link` (both languages; `compose.js`
uses it). The generator calls `link_prompt_nodes(wf, prompt_instance(wf),
...)` on a loaded V3 template.
