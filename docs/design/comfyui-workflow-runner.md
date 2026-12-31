# ComfyUI workflow runner: design skeleton

**Status:** skeleton (December 8, 2026); largely realized as the CLI plus
ComfyUI sidebars (see [GUI vision](#gui-vision)). Vision and open questions only;
nothing here is selected, scheduled or authorized. SC12 in the holding
[ST ComfyUI tools plan](../plans/2026-12-30-st-comfyui-tools.md) owns the work
(was EX1); the retired
[execution plan](../plans/_archive/superseded-prompts/2026-12-07-comfyui-execution.md) keeps the lessons from the retired pilot and its
[technical reference](../plans/_archive/superseded-prompts/2026-12-07-comfyui-execution.md#technical-reference-retired-integration).
Generation and deployment are owned by the
[source-driven workflow design](art-workflow-generation.md); this runner
only consumes their output.

## Vision

**One runner, two classes of subject.** Pick one or more library images
and one or more workflows, and the runner renders every combination as a
batch, ready to compare side by side. ComfyUI does the rendering; nobody
has to hand-build a workflow per image or wire inputs inside ComfyUI.

| Class | Subjects | Workflows | What the batch is for |
| --- | --- | --- | --- |
| Characters | Cast heroes with their own workflow sets (Angels, Sisters) | Their character-specific workflows | Compare new images or seeds across that hero's stages and variants. |
| Non-characters | Anyone else in the library (Various, Prospects, Models...) | The generic sets (`Female` now, `Male` later), applied to any image | Try an identity across many workflows without pre-creating workflows with pre-selected images. |

The engine is the same for both. The only difference is how the batch is
assembled: which workflows are offered for the chosen images. Once the
batch exists, planning, submitting, tracking and collecting are identical.

**An interactive GUI, not just a viewer.** The runner's GUI goes beyond
today's read-only library pages: you choose images and workflows, see the
planned grid, launch the run, watch progress and review the results there.
Every action still maps to a CLI command, so the command line stays the
backbone and anything the GUI does can be scripted.

## Purpose

Take images from the library, pick existing deployed workflows, and
request a batch of renders, with every path and name derived from one
naming structure. Then browse and compare the results and promote the
chosen ones. The command line is the backbone; a local interactive GUI
drives the same commands.

## The simplest long-term shape

One run is a small request:

```text
images [1..m] x workflows [1..n] x count (+ optional seed list) -> m x n x count jobs -> outputs
```

Everything else is derived:

- **No new workflow files per run.** The runner reads a deployed or curated
  workflow as it is, binds the subject image and a seed, and sends a
  per-job graph. Generation never learns about runs.
- **No hand-made bindings.** Which input a workflow needs comes from its
  stage (the existing `inputRoles` map in `workflows/workspaces.json`, for
  example `alpha/prime` takes a `photo` and `alpha/bare` takes a `prime`).
  Which image fills it is the user's choice at run time, never assumed.
- **One naming rule.** Output folders and names follow the shared
  prefix rule from the source-driven design plus a run identity, so a
  result's path says where it came from.
- **One record per run.** A receipt holds the request, the resolved graph
  hashes, the server it went to and each job's state. Nothing is
  resubmitted automatically.

## Building blocks

| Block | Role | Raw material from the pilot |
| --- | --- | --- |
| Catalogue | Read-only lists of library images (with category, person, derivative sizes) and runnable workflows (workspace, stage, input role, engine). | Gallery source scan, `repo_files`/workspace status. |
| Planner | Turns a request into jobs: subject x workflow x seeds, resolved paths and names. Pure and testable offline. | Request schema, `make_request`. |
| Graph binder | Loads the workflow, sets the input image, seed and `filename_prefix`, and produces the API graph. | `compile_ui`, `widget_values`, `validate_graph`. |
| Server client | Probe, upload or stage inputs, submit, poll, reconcile. Loopback only. | `probe_server`, `submit`, `status`, `reconcile`. |
| Collector | Matches returned files to jobs, hashes them and reads PNG lineage. | `status` output checks, `png_lineage`. |
| Browser and promote | Lists outputs, lets the user choose, copies chosen images into the library with a sidecar. | `reference_outputs` page and `pull`. |
| GUI | Local app over the blocks above. | Static Gallery selector and outputs page. |

## Generic subjects

Character heroes (Angels, Sisters) have their own workflows. Anyone else
(Various, Prospects, Models and so on) uses the generic `Female` workflow
set as the pattern, with a generic `Male` set later. The runner chooses the
workflow family from the subject's category; the user can override it.

## Command line (proposed backbone)

One launcher with subcommands, each with a read-only preview:

| Command | Does |
| --- | --- |
| `run catalogue [--images\|--workflows] [filters]` | List what can be run. |
| `run plan --images I... --workflows W... --count N` | Show the jobs grid, seeds, input bindings and output paths. Writes nothing. |
| `run check` | Probe the server: version, roots, nodes, models. |
| `run start PLAN [--apply]` | Submit within queue policy; write the receipt. |
| `run status [RUN] [--refresh]` | Job states from the receipt, refreshed from the server. |
| `run reconcile RUN JOB` | Resolve an uncertain submission without resending. |
| `run outputs [filters]` | Browse results. |
| `run promote MANIFEST [--apply]` | Copy chosen results into the library. |

## GUI vision

**Realized differently (December 27–30, 2026).** What was built is this
runner as the command line (`bin\batch-queue.cmd`, deploy and the generator)
plus sidebar tabs inside ComfyUI (ST Queue, which absorbed ST Batch in
SC11, ST Jobs, ST Live and
ST Upgrade). The tabs queue through the ComfyUI editor itself, so open
decisions 2–4 below did not need answering. See the
[ST ComfyUI panels design](st-comfyui-panels.md). The standalone local GUI
below stays a fallback, to build only if ComfyUI's native limits are reached
(user, December 29). Chained stages and keepers are in the
[chain design](st-chain.md).

The original vision was a local page (loopback only) for:

- browsing library images by category or person, with the derivative sizes
  each workflow needs;
- browsing workflows by workspace, stage and input role, including the
  generic `Female` set for non-characters;
- composing a run (several images x several workflows x count), seeing the
  planned grid, then launching it from the page;
- watching the queue and job states;
- comparing outputs in an images-by-workflows grid next to the sources,
  and promoting or discarding them;
- reopening any past run from its receipt.

The GUI has no logic of its own: every button calls the same functions as a
CLI command.

## Open decisions

1. **Folder and name structure** for runs and outputs: where the run
   identity sits relative to the workflow's prefix (for example
   `<prefix folder>/<subject>/<run>/` or `<runs root>/<run>/<prefix path>`),
   and the subject label for people without a cast name.
2. **Getting an API graph:** convert UI workflows at run time (the pilot
   handled one reviewed topology), or emit an API-format copy at `make`
   time from the known ST templates. Curated workflows need an answer
   either way.
3. **Input transport:** copy the subject into the server's input root, or
   use ComfyUI's image upload endpoint (to be verified on the server
   version in use).
4. **Batching:** N jobs with distinct seeds, or one job with a batch size.
5. **Which workspace/server** a run targets when a workflow is deployed to
   several homes.
6. **GUI technology:** the GUI must launch runs directly (December 8
   direction), so a read-only static page that exports commands, as the
   pilot did, is not enough. A small loopback-only local server that calls
   the same functions as the CLI is the likely shape; its framework and how
   it relates to the existing library pages are open.
7. **Receipt and output retention:** where receipts live and how long
   unpromoted outputs are kept (no automatic pruning).

## Non-goals

- Editing generated prompts, repository workflows or generation config.
- Rendering as a side effect of `make` or `deploy`.
- Treating synthetic results as identity evidence.
- Remote or shared-network servers.
