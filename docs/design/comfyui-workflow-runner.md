# ComfyUI workflow runner: design skeleton

**Status:** skeleton (December 8, 2026). Vision and open questions only;
nothing here is selected, scheduled or authorized. The holding
[execution plan](../plans/2026-12-07-comfyui-execution.md) owns the work
(EX1), the lessons from the retired pilot and its
[technical reference](../plans/2026-12-07-comfyui-execution.md#technical-reference-retired-integration).
Generation and deployment are owned by the
[source-driven workflow design](art-workflow-generation.md); this runner
only consumes their output.

## Purpose

Take an image from the library, pick an existing deployed workflow, and
request a batch of renders, with every path and name derived from one
naming structure. Then browse the results and promote the chosen ones.
The command line is the backbone; a local GUI drives the same commands so
that browsing and choosing is easy.

## The simplest long-term shape

One run is a small request:

```text
subject image + workflow + count (+ optional seed list) -> N jobs -> outputs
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
| `run plan --image I --workflow W --count N` | Show jobs, seeds, input binding and output paths. Writes nothing. |
| `run check` | Probe the server: version, roots, nodes, models. |
| `run start PLAN [--apply]` | Submit within queue policy; write the receipt. |
| `run status [RUN] [--refresh]` | Job states from the receipt, refreshed from the server. |
| `run reconcile RUN JOB` | Resolve an uncertain submission without resending. |
| `run outputs [filters]` | Browse results. |
| `run promote MANIFEST [--apply]` | Copy chosen results into the library. |

## GUI vision

A local page (loopback only) for:

- browsing library images by category or person, with the derivative sizes
  each workflow needs;
- browsing workflows by workspace, stage and input role, including the
  generic `Female` set for non-characters;
- composing a run (image + workflow + count), seeing the plan, then starting
  it;
- watching the queue and job states;
- reviewing outputs side by side with the source, and promoting or
  discarding them;
- reopening any past run from its receipt.

The GUI never has its own logic: every button maps to a CLI command.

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
6. **GUI technology:** a static page that exports commands (as the pilot
   did) or a small local server that calls the same functions.
7. **Receipt and output retention:** where receipts live and how long
   unpromoted outputs are kept (no automatic pruning).

## Non-goals

- Editing generated prompts, repository workflows or generation config.
- Rendering as a side effect of `make` or `deploy`.
- Treating synthetic results as identity evidence.
- Remote or shared-network servers.
