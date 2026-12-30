# 2026-12-07: ComfyUI workflow execution

**Status:** dropped (archived December 30, 2026 at the
`work/sandbox-rebase-acceptance` branch close; historical record; do not
execute as backlog). The user retired this plan in the final branch
review: Harbor's ST sidebars now queue and track jobs inside ComfyUI, so
EX1 moved to SC12 in the
[ST ComfyUI tools plan](../../2026-12-30-st-comfyui-tools.md). The lessons,
requirements and the user's words below are kept for SC12.

**Stream:** a future execution stream, separate from the workflow
stream's [art base sets plan](../completed/2026-12-10-art-base-sets.md), which generates
prompts and workflows and deploys them to workspaces. This plan owns running
the deployed workflows in ComfyUI and bringing the chosen results back. It
took over WFP8 from the archived
[source-driven art pipeline plan](../completed/2026-12-03-source-driven-art-pipeline.md). The target shape and open decisions are sketched in
the [workflow runner design skeleton](../../../design/comfyui-workflow-runner.md).

## Why a separate plan

The earlier execution code was added to the generation and deployment tools
step by step: the reference-render pilot, finals, input copying and denoise
adjustment. By December 2026 it made up about a fifth of
`comfy_workflows.py`, coupled generation to render state, and spread one
lifecycle across many launchers. WFP2.L1 (G3, G4, G7) retired all of it on
December 7 so that generation stays simple. Execution is to be rebuilt as
its own layer, not patched back onto generation or deployment.

## Lessons from the retired code

- **Frozen requests work.** A request that copies its exact source bytes,
  hashes, seeds and graph before anything runs made results reproducible
  and reviewable after the sources moved.
- **Receipts, not retries.** Recording intent before each submission and
  never retrying a POST automatically avoided duplicate jobs. Uncertain
  submissions need an explicit reconcile step against server history.
- **Probe before running.** A read-only server check (nodes, models, input
  and output roots) found a misspelled input root before any upload.
- **Share the queue politely.** Wait for an idle server by default, add jobs
  at the tail only when asked, never interrupt or clear other work, and stop
  at the server's queue capacity.
- **Browse and pull are separate from running.** An outputs browser over
  ComfyUI's own folders, with an explicit pull of chosen renders into the
  library, kept selection a human decision. Pulled renders are synthetic and
  never identity evidence.
- **Route by verified context, not display names.** Parsing person names
  from paths or prefixes was fragile (R44 below).
- **Do not hard-code prompt bindings.** The pilot mapped recipe IDs to
  hand-made prompt files in code, which then leaked into generation as
  reserved names. Execution should read deployed workflows as they are.
- **Keep lifecycle state out of generation.** Finals replay, input sync and
  denoise rewrites inside `make`, `pull` and `setup` made those commands
  hard to reason about.

The removed code is in git history before the R1e commit; its earlier
history is in the archived
[reference rendering plan](2026-10-25-reference-rendering.md).

## Technical reference (retired integration)

Recorded December 7 from the removed code so a rebuild does not have to
rediscover it. Treat it as evidence of what worked, not a design.

**Where the code is.** Read it with `git show <commit>~1:<path>`:

| Area | Retired in | Paths |
| --- | --- | --- |
| Reference pilot (request, compile, submit, run, status, reconcile, outputs, Gallery, comparison) | `fc86ee5be` | `tools/workflows/reference_{rendering,execution,outputs,gallery,comparison}.py` and tests, `.github/skills/comfyui-rendering/SKILL.md`, `data/schemas/reference-render-request.schema.json` |
| Finals and candidates (tolerant name parsing, slots) | `77cf36503`, `cf86fedf5` | `tools/workflows/finals.py`, `finals-record` schema |
| Input pull/status and denoise plan | `ad4cb4f05` | `pull_inputs`, `inputs_status`, `denoise_plan`, `cmd_denoise` in `tools/workflows/comfy_workflows.py` |

**Server contract.** Plain HTTP to an explicit loopback IP and port
(`127.0.0.1:8188` was the live Sovereign Females server, ComfyUI 0.38.2,
970 node types). The client refused proxies, redirects, credentials and
URL paths, capped response sizes and used short timeouts.

| Call | Use |
| --- | --- |
| `GET /system_stats` | Version and `system.argv`; `--input-directory` and `--output-directory` were compared with the expected roots. This is how the misspelled input root (`Sovereigh Females`) was found. |
| `GET /object_info` | Node catalogue: required nodes present, every input name known, and model choices (`UNETLoader.unet_name`, `CLIPLoader.clip_name`, `VAELoader.vae_name`, `LoraLoader.lora_name`) available. |
| `GET /queue` | `queue_running` and `queue_pending` lists; item `[1]` is the prompt ID and `[3]` holds `client_id` and `extra_data`. |
| `POST /prompt` | Body `{"prompt": <API graph>, "client_id": <uuid>, "extra_data": {"extra_pnginfo": {...}}}`. Reply `prompt_id`; `node_errors` or HTTP 400 means rejected. |
| `GET /history/<prompt_id>`, `GET /history?max_items=64` | `status.status_str` (`error`), `status.completed`, and `outputs.*.images[]` with `filename`, `subfolder` and `type` (`output`). |

**UI graph to API graph.** Deployed workflows are UI-format JSON (`nodes`,
`links`, `widgets_values`, `definitions.subgraphs`); `/prompt` needs the API
format (`{id: {class_type, inputs}}`). The pilot converted only one
reviewed topology (one `LoadImage`, one Qwen subgraph, one `SaveImage`):

- Map `widgets_values` to widget-backed inputs by order. `KSampler` and
  `PrimitiveInt` store an extra "control after generate" value
  (`fixed`/`randomize`/...) after the seed, which must be dropped.
  `LoadImage` keeps only `image`.
- Subgraph links whose origin is `-10` come from the subgraph's exposed
  inputs; resolve them to the outer link or the outer widget value.
- Refuse bypassed or muted nodes (`mode` not 0) and unreviewed node classes;
  drop `Note`/`MarkdownNote`.
- Set the seed, the `LoadImage` file and the `SaveImage` `filename_prefix`,
  then keep only nodes reachable from `SaveImage`.
- Validate against `/object_info` before every submission.

A general converter (or saving API-format workflows alongside UI ones) is
an open EX1 design choice.

**Submission and job states.** `compiled` -> `submission-uncertain`
(written with a fresh `client_id` before the POST) -> `queued`/`running` ->
`completed`, or `rejected` (HTTP 400), `failed` (server error or no owned
outputs) and `history-missing` (neither queue nor history knows the
prompt). Receipts were written atomically under a lock file in
`<storage generation root>/reference/<batch>/` (`request.json`,
`compiled.json`, `execution.json`, `jobs/<id>/workflow-api.json`).
`reconcile` searched queue and recent history for exactly one entry with
matching `extra_pnginfo` batch/job, `client_id` and identical graph, and
only then recorded the prompt ID; zero or several matches stayed on hold.
Nothing was ever resubmitted automatically.

**Queue policy.** Default `wait-idle`: submit only when no foreign jobs are
running or pending. `append-one` adds at the normal tail. An optional
pipelined depth (1-16) kept that many owned jobs queued. Limits: queue
capacity 200, 64 jobs per run, a 6-hour deadline, and poll intervals of
1-60 s. A failed read-only poll retried within the deadline without
posting.

**Collecting outputs.** Accept only `type: output` images whose folder
equals the job prefix's folder and whose filename starts with
`<prefix name>_`; verify each with Pillow and hash it. ComfyUI writes
`<prefix>_<5-digit counter>_.png` and embeds the API graph (`prompt`), the UI
graph (`workflow`) and each `extra_pnginfo` key as PNG text chunks, which
later recovered lineage without a receipt.

**Browse and pull.** A static page listed every image under the configured
output root (newest first, paged 60/120/240), parsing workspace, stage,
variant and subject from the path. `pull` took a manifest of 1-64 chosen
images, refused any whose size or mtime had changed since listing, skipped
already-pulled hashes, and wrote the original, a grey-padded 944x1104 copy
and a sidecar (`kind: pulled-render`, `synthetic: true`,
`identityCoreEligible: false`, PNG lineage) to
`_generation/library/<stage>/<variant>/`. Files were never overwritten.

**Finals, inputs and denoise.** Finals parsed saved workflow names
`<Hero>_<Engine>_<Stage...>[_NNNNN_].json` tolerantly (exact, then
case-insensitive, then a single clear `difflib` match; ambiguous matches
were refused). `inputs pull` wrote the workspace's chosen `LoadImage`
defaults back into `workspaces.json` (`inputs`, `photos`); `denoise`
derived a starting denoise per workflow from card hints. All three wrote
render state back into generation config, which is the coupling this plan
avoids.

## Principles for the rebuild

1. Execution consumes deployed workflows; it never edits generated prompts,
   repository workflows or the generation configuration.
2. It has its own module, launcher, receipts and output browser, and its
   own read-only preview and check.
3. Job names and output folders follow the shared naming and prefix rule
   from the source-driven plan, so there is one naming system.
4. Each run is bounded and explicit; nothing renders as a side effect of
   generation or deployment.

## Holding item

- EX1 moved to SC12 in the
  [ST ComfyUI tools plan](../../2026-12-30-st-comfyui-tools.md) on December 30;
  the record below is kept as history.
  Design and build on-demand execution (was WFP8).
  Begin with a user review of the
  [runner design skeleton](../../../design/comfyui-workflow-runner.md) and the
  rendering naming and folder contract:
  workflows and outputs follow the shared naming structure under a separate
  top-level rendering folder, instead of photo IDs embedded in names. Then
  build Gallery-selected render jobs on the shared prefix rule and the
  deployment manifest, so there is one naming system and one ownership
  record. Existing pilot outputs, receipts and legacy `reference/<person>/...`
  and `person-first-v2` paths stay readable and are never renamed.
  **Gate:** BS0 workspace acceptance (was WFP7) and the user's execution
  contract decision.
  Requirements carried from reference rendering:
  - R44: route by verified category/person from request context, never by
    parsing display names; define loose Various placement and a stable
    label for unassigned sources; freeze context and source lineage in the
    receipt; handle same-name identities, slug collisions, path length,
    repeated runs and versioned policy.
  - R2/R4: request, resolved and receipt schemas with validator tests;
    offline preview/prepare/check through one thin launcher; job-owned
    workflow clones and explicit input staging, registered in the shared
    manifest so cleanup, pull, reset and deploy cannot touch them.
  - R5: API binding with endpoint/model/node preflight, explicit
    submit/status/collect and durable uncertain-submission recovery.
  - R7/R10/R33: recipe catalogue with unsupported entries listed with a
    reason; pose-choosing Edit recipe; male/animal profiles only after
    suitable sources.
  - R16 with manual P11/P12: branchable stage-to-stage inputs (original or
    generated) without creative warnings or blocks, and deterministic
    promoted-output folders that keep Gallery lineage clear.
  - R9/R1c: agreed storage, backup and retention limits before broader
    batches (no automatic pruning or remote exposure); correct the workspace
    input-directory spelling in a stopped maintenance window.
  - Output roots: the `sharedOutput` and per-workspace `output` keys in
    `workflows/workspaces.json` (WFP2.L1 G8).

## Source (verbatim)

December 6 chat:

> Eventually, I want to write up a brand new plan for working on the
> automatic execution of workflows (but I want to treat that as separate
> from generation) because some files are focused on executing the comfyui
> workflows - not just generating and deploying.

December 7 chat:

> So when it comes to executing the workflows, we need a new plan on how to
> turn that into a real process, so that's not something we need to break
> off into it's own process and not retire directly.  Does that make sense?
> or am I mis-understanding what some of the remaining pieces are.  We should
> discuss so I make sure I know what we're doing.

December 8 chat:

> For running the workflows - what is the simplest long term solution?
> Seems more like having a dynamic generator that can on-the-fly take an
> image from the library, pick an existing workflow, ensure the "paths" are
> what we want - which we need to define the structure and directories and
> names, then request a batch of images.  The entire structure and how
> things work needs much more details and planning - so we just need to have
> enough of the raw materials from the pilot work to re-design the entire
> system and Ideally we have an interactive GUI of our own to use to browse
> the images, workflows available, even using "female" as the generic
> pattern for non-characters, etc... there's a lot that the GUI should be
> able to do to make things easier - but the underlying cli and commands
> are the backbone.  Just expand on that vision, and we need to write up a
> docs/design for the new workflow runner later - if you want to skeleton a
> design doc with information now, that's also fine whatever makes the most
> sense to write it up before we get back to what we have next in our plan.

December 8 chat (follow-up):

> I could even want to pick a batch of images and batch of workflows -
> basically it would allow me to easily generate comparisons between
> multiple images and multiple workflows of an identity without all the
> manual work in comfyu without having to pre-create all the workflows with
> pre-selected images for a non-character, but could also be used for a
> character as well where they already have more character specific
> workflows.  So there are "two classes" of the way it works - for
> characters and non-characters in the library.  That's the last thing to
> add -but is the very high level and intro vision.  One common runner
> engine for both scenarios as it's just the pre-creation of the batch, but
> I also want to be able to launch the runner direct from the GUI - so it's
> not just a view, but a more interactive and richer GUI that our library
> viewers.   Add this to the top of the design with your own wording and
> break-out for the vision.  Then back to R2
