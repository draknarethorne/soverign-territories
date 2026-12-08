# 2026-12-07: ComfyUI workflow execution

**Status:** holding (analysis only; no tasks are active)

**Stream:** a future execution stream, separate from the
[source-driven art pipeline](2026-12-03-source-driven-art-pipeline.md).
That plan generates prompts and workflows and deploys them to workspaces.
This plan owns running the deployed workflows in ComfyUI and bringing the
chosen results back. It replaces WFP8 there.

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
[reference rendering plan](_archive/superseded-prompts/2026-10-25-reference-rendering.md).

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

- [ ] **P2 either** EX1 Design and build on-demand execution (was WFP8).
  Begin with a user review of the rendering naming and folder contract:
  workflows and outputs follow the shared naming structure under a separate
  top-level rendering folder, instead of photo IDs embedded in names. Then
  build Gallery-selected render jobs on the shared prefix rule and the
  deployment manifest, so there is one naming system and one ownership
  record. Existing pilot outputs, receipts and legacy `reference/<person>/...`
  and `person-first-v2` paths stay readable and are never renamed.
  **Gate:** source-driven WFP7 and the user's execution contract decision.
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
