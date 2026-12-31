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

## Components

| Component | Files (`tools/workflows/sovereign_territories_nodes/`) | Role |
| --- | --- | --- |
| ST Batch tab | `web/batch_queue_panel.js`, `web/batch_queue.js`; CLI `tools/workflows/batch_queue.py`, route `batch.py` | Workflow folders × input folders × engines (and templates), with a per-character cap, runs per image, a job count and a time estimate. Queues every job in one reused "ST Batch" editor tab. The CLI previews the same selection and, with `--apply`, posts the plan to the route for the open browser to claim (withdrawn after 60 s); `--yes` skips the panel's confirmation. |
| ST Queue tab | `web/single_queue_panel.js`, `web/single_queue.js` | The open workflow (unsaved edits included) or chosen workflows × inputs × engines, with the same composition rules. |
| Shared queueing | `web/queue_common.js`, `web/st_ui.js` | Loading, image setting, queueing, the shared busy lock, the large-batch confirmation, the view framing, and shared header, marker, progress and thumbnail widgets. |
| Composition | `web/compose.js`, `web/templates.js`, `web/engines.js` | Builds engine copies at queue time, injects `{engine}`/`{variant}` into hand-made prefixes, and lists `_templates` templates (`ST<n>_<Engine>_<Stage>[_V<k>]`; a non-V2 version becomes part of the engine name, for example `Qwen_V3`). |
| ST Jobs tab | `web/jobs_panel.js`, `web/jobs_view.js`; route `jobs.py` | Next up, running, last finished with thumbnails, batches, and timings by engine and by stage and engine. Estimates use only matching stage and engine timings (3+ jobs), never borrowed. A light summary from ComfyUI's `/api/jobs` is used before the route is loaded. A sidebar badge counts the queued jobs. |
| ST Live tab | follower in `web/queue_common.js`; route `/sovereign/running_workflow` (`__init__.py`) | Loads the newest finished job (with its outputs, compare and resolved prefix) into an "ST Live" editor tab. It follows only while an ST tab is open, so it never replaces a workflow being edited. ComfyUI sends progress events only to the queueing session, so "last finished" is the reliable view. |
| ST Upgrade tab | `web/upgrade_panel.js`, `web/upgrade.js`; route `upgrade.py` | Rebuilds older `_` workflows on the standard template, keeping the prompt, image and naming; text-to-image workflows convert in place. Accepts every older generation, always ([upgrade rule](workflow-template-versions.md#upgrading-older-workflows-always-supported)). Upgrades in place after a backup to `<install>/.sovereign/workflow-backups/<run>/`, moves other engines into `<folder>/<engine>/`, and optionally writes engine copies. |
| Folder Queue button | `web/folder_queue*.js` | The original node button: queues the loader's folder one image at a time (capped at 10 per character). |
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
- **One ST Queue tab** (proposed, December 30, user): merge ST Batch
  into ST Queue; see [below](#one-st-queue-tab-proposed).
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

## One ST Queue tab (proposed)

**Status:** proposed December 30, 2026 (user: "combine the ST Queue and
ST Batch tabs into ST Queue"); not built. Task: SC11 in the
[ST ComfyUI tools plan](../plans/2026-12-30-st-comfyui-tools.md#tasks).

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
     (unsaved edits included; "Use the open workflow" re-reads it).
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
  `ST_TABS` and `SIDEBAR_IDS` keep "ST Batch" for one release, so a saved
  layout or a scratch tab from before the merge is still recognised.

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
