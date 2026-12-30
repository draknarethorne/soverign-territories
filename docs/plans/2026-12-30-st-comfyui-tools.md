# 2026-12-30: ST ComfyUI tools, next series

**Status:** holding (workflow stream). **Gate:** the
[candidate templates plan](_archive/completed/2026-12-22-art-candidate-templates.md) closed
with its branch (`work/sandbox-rebase-acceptance`) on December 30, so the
gate is met; the user chooses which tasks start, alongside the V3 work.
Nothing here is active until then.

**Stream:** the workflow stream. Harbor leads this plan (the ST sidebars,
the command line and the engine trials).

**Design:** [ST ComfyUI panels](../design/st-comfyui-panels.md) (as built),
[ST chain](../design/st-chain.md) (proposed) and
[art prompts and engines](../design/art-prompt-engines.md).
**Evidence:** the [art engine trials](../analysis/art-engines/README.md).
The candidate templates plan keeps the build history and the user's words.

## Outcome

The user builds and runs chains of workflows for each hero from the
ComfyUI sidebars and the command line instead of walking images up and
down the stages by hand. Chosen renders become keepers that any stage can
start from, every job's timing survives a restart, and regeneration after
a data tweak is quick enough to do often.

Prompt, pose and template work (V3) is not here. It is in the
[V2 prompts prototype plan](2026-12-22-art-workflow-v2-prompts-prototype.md#transfers-from-the-candidate-templates-plan-december-30),
where poses lead (tasks PV1 to PV6).

## Tasks

Transferred from the candidate templates plan on December 30 (user: "I
think most of them are V3 - we just need a few things completed"). Each
task links its source, which keeps the detail.

- [ ] **P1 ai+you** SC1 Choose generated images and keepers in the ST
  tabs. Pick chosen source images, not just folders and counts, in ST
  Batch and ST Queue; save a chosen render into Inputs, in a subfolder
  belonging to the image it came from, so a later stage starts from it.
  Copy rather than rename, so the filename still names the workflow that
  made it, and keep its metadata for image-to-image traceability. Model
  it on ComfyUI's image selector (All, Imported, Generated) plus "save
  as keeper". Source: the candidate plan's December 29 parking entry and
  the [keepers design](../design/st-chain.md#keepers).
- [ ] **P1 ai+you** SC2 ST Chain: run a chain of stages for one hero with
  hand-pick, auto-pick or no pick, starting at any stage or keeper, from
  preset chains with pre-ticked workflows that the user can extend when
  working interactively. Settle the
  [open decisions](../design/st-chain.md#open-decisions) first. Depends
  on SC1 (keepers) and benefits from SC3 (estimates).
- [ ] **P2 ai** SC3 Persistent job timings: log each finished job (prompt
  ID, engine, stage, workflow, input, output, start, end, outcome, image
  size) under the install's `.sovereign\` folder, for ST Jobs estimates
  and the engine trials. Design:
  [panels, Next](../design/st-comfyui-panels.md#next).
- [ ] **P2 ai** SC4 Quicker regeneration for data tweaks: rebuild and
  deploy only the workflows whose source data changed, with a durable
  per-scope "deploy pending" record cleared only by a successful deploy
  and check, so a failed deploy, an edit inside an install or a home
  change is never skipped. December 29 measurements and the risks are in
  the candidate plan's "Quicker regeneration" entry. The FireRed cleanup
  already removed about half of the December 29 writes; measure the next
  full refresh before building.
  December 30 (user, final branch review): SC4 is the one owner for
  regeneration speed and ergonomics. It also carries Phase 1a's
  [BS4a](2026-12-22-art-base-sets-phase-1a.md#bs4-refresh-speed-prerequisites)
  (the 8.6-minute no-change baseline and the measured options) and the
  open topics' AT24 (byte-compared prompt writes, one read-only drift
  check usable in CI, one deploy over all workspaces with a summary
  table, and `status --backup` on a run with no backup). Their records
  keep the detail.
- [ ] **P2 ai+you** SC5 Image sizes per machine (candidate NT7, NT7a,
  NT7b, NT7d, NT9h). User direction (December 30): make 1248x1664 the
  shared default and let each machine set its own size, as Beacon does
  with 944x1104 in its git-ignored `machine-tuning.local.json`. Before the
  shared default changes, every workspace's likeness Universes need a
  1248x1664 build (today only Sovereign Test has them: Sovereign Females
  and People), because deploy refuses a workspace whose Universes were
  built at another size. **Stop and ask** before changing `standardSize`
  or the likeness size; also decide the head and chest crops (NT7a), the
  derivative fit report (NT7b) and the global `photos` map (NT9h).
- [ ] **P3 ai** SC6 Partial denoise on Qwen 2.1 (candidate NT8a): an
  image-to-image start option in the template; design and test first.
- [ ] **P3 ai** SC7 Polish the ST tabs: thumbnails in ST Live's and ST
  Batch's job lists, and ST Batch and ST Queue laid out centred like the
  other tabs (the remainder of the candidate plan's polish entry).
- [ ] **P3 ai** SC8 An "ST Assets" panel like ComfyUI's Assets: choosing
  an output shows the image, its source input and an image compare of
  the two.
- [ ] **P2 ai+you** SC9 Workspace clean-ups (candidate NT9f, NT9g and
  NT9i; NT9d and NT9e moved back to the candidate plan's branch-close
  workspace refresh on December 30): decide whether Sovereign Females
  gets the candidate engine workflows and whether to prune its `3d/`
  inputs; confirm deleting `tmp\harbor-test-1248`.
- [ ] **P3 ai+you** SC10 Engine trial measurements (candidate NT5's
  remainder): peak VRAM and identity scores across the `0_Edit` series,
  turbo against full quality, and plain Qwen without the 4-step turbo
  LoRA (20 to 40 steps) against Qwen21. Record results in the
  [engine trials](../analysis/art-engines/README.md).
- [ ] **P2 ai** SC11 One ST Queue tab (December 30, user): merge ST Batch
  into ST Queue, whose "Workflows from" drop-down offers the user's three
  selections: the open workflow, chosen workflows (selected directly,
  now across folders) and folders (today's ST Batch). The command-line
  hand-off (`bin\batch-queue.cmd --apply`)
  queues through it. With the open workflow, the photo already in its
  Load Image node can be the input (like the standard Run, but fanned out
  across the chosen engines), also offered from a small floating run bar
  (December 30, user). Do it before SC1 and SC7, so picked images, keepers
  and the layout polish are built once. Design:
  [one ST Queue tab](../design/st-comfyui-panels.md#one-st-queue-tab-proposed).
- [ ] **P3 ai+you** SC12 Library-driven execution (was EX1 in the
  [ComfyUI execution plan](_archive/superseded-prompts/2026-12-07-comfyui-execution.md#holding-item),
  archived December 30, user, final branch review): pick a batch of
  library images and a batch of workflows and run them from a GUI or the
  command line, for characters and non-characters alike, with frozen
  requests, receipts instead of automatic retries, a read-only server
  probe and polite queue sharing. Build it on the ST Queue (SC11) and
  keepers (SC1) rather than as a separate runner. Start with the user's
  review of the
  [runner design skeleton](../design/comfyui-workflow-runner.md) and the
  rendering naming and folder contract; the archived plan keeps the
  lessons, the carried requirements (R44, R2/R4, R5, R7/R10/R33, R16,
  R9/R1c, output roots) and the user's words. Its BS0 gate was met on
  December 30.
