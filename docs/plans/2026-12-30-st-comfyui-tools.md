# 2026-12-30: ST ComfyUI tools, next series

**Status:** holding (workflow stream), except SC13, which is active on
Harbor since December 30. **Gate:** the
[candidate templates plan](_archive/completed/2026-12-22-art-candidate-templates.md) closed
with its branch (`work/sandbox-rebase-acceptance`) on December 30, so the
gate is met; the user chooses which tasks start, alongside the V3 work.
Nothing here is active until then. December 30 (user): SC13, the
field-free prefix node, is more urgent than the other next-phase
priorities; its [plan](#sc13-field-free-prefix-node) was approved the
same day and it starts next on Harbor.
**Order (user, December 30, after the collaboration closeout):** SC13
first (started December 30), then SC11, SC1, SC3, SC4, SC2, and SC7 with
SC8. SC5 and SC9 wait for the user's decisions; SC6, SC10 and SC12 come
later. The user's message is in the [SC13 sources](#sources-verbatim).

**Stream:** the workflow stream. Harbor leads this plan (the ST sidebars,
the command line and the engine trials).

**Design:** [ST ComfyUI panels](../design/st-comfyui-panels.md) (as built),
[ST filename prefix](../design/st-filename-prefix.md) (proposed, SC13),
[ST chain](../design/st-chain.md) (proposed) and
[art prompts and engines](../design/art-prompt-engines.md).
**Evidence:** the [art engine trials](../analysis/art-engines/README.md)
and the [prefix-field analysis](../analysis/st-comfyui/2026-12-30-prefix-fields.md).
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
- [x] **P2 ai** SC11 One ST Queue tab (December 30, user): merge ST Batch
  into ST Queue, whose "Workflows from" drop-down offers the user's three
  selections: the open workflow, chosen workflows (selected directly,
  now across folders) and folders (today's ST Batch). The command-line
  hand-off (`bin\batch-queue.cmd --apply`)
  queues through it. Do it before SC1 and SC7, so picked images, keepers
  and the layout polish are built once. Design:
  [one ST Queue tab](../design/st-comfyui-panels.md#one-st-queue-tab).
  Phase 1a (December 31, user: pose swap proven in 1a): SC11 comes first
  in Harbor's pose slice, and keeps panel state (selections, ticked
  engines, expanded folders) across sidebar switches.
  Done December 31 (Harbor): `single_queue.js` gained `SOURCES`, `choose`,
  `sourceEngines`, `planJobs` and `folderJobs` (tests in
  `single_queue.test.mjs`: every option plans one shape, the command-line
  list maps to the folders option, picks survive browsing another
  folder); `single_queue_panel.js` is the one tab and takes the
  `sovereign-batch` command-line event; `batch_queue_panel.js` is deleted
  and `comfy-nodes` removes installed copies (`RETIRED_NODE_FILES`, with a
  backup; tested). Installed in all 11 installs; checked in Sovereign
  Test's browser (two folders' picks kept through a sidebar switch,
  Preview for chosen and folders, "Queue all" label; nothing queued).
  A live `batch-queue.cmd --apply` was not run (it would render).
- [ ] **P3 ai** SC11b Run the open workflow on its own photo (December 30,
  user; split from SC11): with the open workflow, the photo already in its
  Load Image node can be the input (like the standard Run, but fanned out
  across the chosen engines), also offered from a small floating run bar
  (December 30, user). Whether the run bar is still wanted is open.
  Design: [one ST Queue tab](../design/st-comfyui-panels.md#one-st-queue-tab).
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
- SC13, the field-free prefix node (December 30, user; most urgent), has
  its own section [below](#sc13-field-free-prefix-node).
- [ ] **P3 ai+you** SC14 Realign `docs/art` with the current design and
  plans (December 30, user; "when we get time", not started). Review
  each `docs/art` document against the latest plans, the decisions from
  the sandbox-rebase branch and the ComfyUI sidebar and custom-node way of
  working (`docs/design/st-comfyui-panels.md`,
  `docs/design/st-filename-prefix.md` and the other `docs/design` pages).
  For each document, decide one of three things. Keep it and update it. Move
  its still-valid rules into the owning design document or plan, and link
  to them. Or archive it under `docs/art/_archive/` following the
  [archive guide](../guidelines/ARCHIVE-GUIDE.md), and fix incoming
  links. Propose the classification to the user before moving anything.
  The user's words are in the [SC14 source](#sc14-source-verbatim).
- [ ] **P1 ai+you** SC15 Swap nodes, GUI side (December 31, user; the
  V3 template POC). Harbor builds the ComfyUI side of Beacon's
  [runtime swap nodes](../design/art-prompt-slots.md#runtime-swap-nodes-proposal-december-31):
  the ST Prompt and ST Adaptations (the swap node) node classes and widgets, the server
  route that lists a workflow's slots, the ST Queue slot pickers (single
  and batch, the union across selected workflows), ST Upgrade and
  `convert` inserting the two nodes in front of an older prompt, the
  engine subgraph's prompt becoming a linked (so not editable) input, the
  negative prompt passed only to engines that use one, and the swap's
  `variant` output feeding the prefix node. Beacon owns the shared slot
  module, the registry, the per-workflow choice catalogues (filtered by
  `_set` and `_base_set`; hand-made workflows get the whole catalogue)
  and the generator and templates. **Gate:** Beacon's PV7 swap POC
  (the storage approach agreed), Q-095bbee8af3a-1 (which slot names the
  variant) and SC11 (one ST Queue tab, so slot pickers are built once).
  The user's words are in the [SC15 source](#sc15-source-verbatim).
  Decided December 31 (user): two nodes; the folder queue node kept as
  the per-workflow quick run on the shared job builder; engine rendering
  at run time in the swap node (`compose.js` only rewires); a generator
  `set` stamp; the variant linked to the prefix node. The swap is proven
  for `Pose` end to end in Phase 1a on `ST2_Qwen21_Edit_V3` (SC17f). Steps:
  [Phase 1a pose slice](../design/st-comfyui-panels.md#phase-1a-pose-slice-harbors-side).
  Words the user sees (December 31, user): the switch is **Adaptations**
  (off: "Use current prompt"); each thing that can change (Pose,
  Background) is an **option**, shown in titled groups and labelled by
  name; what is picked is a **choice**, with an "(all poses)"-style choice
  for each option
  ([what the user sees](../design/st-comfyui-panels.md#what-the-user-sees-adaptations)).
  The swap node is shown as **ST Adaptations**. "Option" is a working
  word until Beacon's slot registry defines the groups and their names.
  **Progress (2026-12-31, Harbor):** slice step 3 is built and
  installed-verified in Sovereign Test, with no renders. It covers ST Prompt, ST Adaptations
  (Pose only, `group › name` labels, set narrowing), the published
  `st-slot-choices.json`, the `/sovereign/slot_choices` route and the
  stamp cache key. Two stand-ins wait on a refactor agreed with Beacon (code rule
  above, [SC15 source](#sc15-source-verbatim)): the engine-word strip
  before `render`, and the group labels
  ([as built](../design/st-comfyui-panels.md#as-built-st-prompt-and-st-adaptations)).
  **Slice step 4, compose (2026-12-31, Harbor):** an engine copy of a V3
  workflow is no longer rendered at queue time. `compose.js` carries ST
  Prompt and ST Adaptations into it with every widget and links them to
  the engine's prompt subgraph, through the new shared `web/prompt_link.js`.
  That module is also the insertion ST Upgrade and convert (step 6) will
  use, and it links ST Adaptations' `variant` to the prefix node's.
  Fixture-tested and installed in Sovereign Test (files served); there is
  no V3 workflow to queue yet. The Python twin for the generator waits on
  Beacon's V3 generator design. The folder queue button is on the shared
  job builder too (December 31): it uses ST Queue's loop, image lister and
  single queueing pass (fixing a gap where it and ST Queue could drive the
  active tab at once), and ST Queue's Cancel stops it. Fixture-tested and
  installed (served; not clicked, as that would render).
  **Slice step 5, ST Queue pose picker (2026-12-31, Harbor):** ST Queue
  has an Adaptations control (switch, and per option: workflow setting,
  current, all poses, or picked choices). Picked choices multiply the
  jobs, and workflows without ST Adaptations run as saved and are listed
  ([as built](../design/st-comfyui-panels.md#as-built-st-prompt-and-st-adaptations)).
  New pure `web/adaptation_jobs.js` with its fixture test, and
  `web/adaptations_panel.js`. Fixture-tested and installed in Sovereign
  Test (files served byte-identical); not queued, as there is no V3
  workflow yet and queueing would render. The command-line batch still
  queues as saved.
  **Slice step 6, the V2-to-V3 rule (2026-12-31, Harbor):** one rule for
  ST Upgrade and deploy convert, `upgradeToV3` / `upgrade_to_v3`, built and
  fixture-tested in both languages
  ([as built](../design/st-comfyui-panels.md#panels)). The command line's
  `--version V3` (upgrade, copy, inplace; default the baseline, as agreed
  in Q-095bbee8af3a-17) is built and tested, and the ST Upgrade panel's
  "Template version" choice is built, tested and installed in Sovereign
  Test (files served byte-identical; no upgrade applied). The `_V3` name
    word is withdrawn (user direction: generated names go engine- and
    version-free). **Readers built (2027-01-01, Harbor):** the engine-of
  readers take the version from the `extra.st_version` stamp (served by
  the new `/sovereign/workflow_versions` route, read by
  `workflow_versions.py`, so a name carries no version), then the engine
  from the folder, else that version's standard engine; there is no
  name-word step, because MiniMax main-folder files would otherwise drop
  out of the engine lists. A non-baseline workflow takes its stage from
  the stage folder when its short name has none; V3 workflows never
  compose from Qwen. Fixture-tested in both languages with a
  Python-against-panel parity test; V2 behaviour unchanged (all existing
  queue tests pass). **Deploy of `_v3` built (2027-01-01, Harbor):**
  `deploy --version V3` (`v3_deploy.py`) puts each V3 workflow in its V2
  twin's workspace folder; a differing file is kept unless `--mode
  rebuild`, and status no longer counts repeated stamped short names as
  duplicates. It places the files `_v3` holds (so Beacon's collapsed
  `pose/Pose.json` deploys) and backs up then removes a stamped V3 file
  `make` no longer generates, never `_custom`/`zz_`. Fixture-tested; all 42
  current files place. **Deployed to Sovereign Test (2027-01-01, after the
  user's restart):** 42 new under `Female/0_Edit`; the
  `workflow_versions` route reports all 42 as V3; a command-line batch
  preview of `Female/0_Edit/pose` lists `Pose.json` and the kept poses
  under Qwen21 (the version's standard engine) and not under Qwen. The
  panels' own modules, run in the browser after a page reload, agree: 42
  versions, `pose` and `background` list each V3 workflow once as
  installed Qwen21, and only Qwen21 is shown and ticked. A page opened
  before `comfy-nodes` installed the new JS kept the old modules and saw
  no versions (every V3 file read as V2 Qwen) until reloaded. No renders.
  Next: the user's own look at ST Queue.
  **Pose negative line, node side (2027-01-01, Harbor; Q-3747a11e71cd-12
  option (a)):** ST Adaptations has an optional `negative` input and a
  last `negative` output; `slot_negatives.py` swaps the chosen option's
  first negative line (rule in the design's node table). Beacon agreed
  the key and rule, added `negatives` to body-view choices, wired ST
  Prompt → ST Adaptations → `prompt_1` in both `prompt_link` twins and
  collapsed the 6 Female `0_Edit` poses into `pose/Pose.json`. Nodes,
  `prompt_link.js` and the catalogue are installed in Sovereign Test
  (2027-01-01). `deploy --version V3 --mode rebuild` ran at 09:43: 40
  files updated and the two pose copies removed after a backup. It was
  meant as a preview, but deploy writes unless given `--dry-run`, so it
  ran a few minutes before the restart. Nothing was queued in between.
  After the restart the live node has 4 outputs and the `negative`
  input. The deployed `Pose.json` links ST Prompt's negative through ST
  Adaptations to the engine's `prompt_1`. `deploy --templates` then
  added `ST2_Qwen21_Edit_V3.json` to Sovereign Test's `_templates`
  beside the unchanged V2 twin. No renders.
  **Stand-ins retired (2026-12-31, Harbor with Beacon):** Beacon built the
  shared `scene_of` and `render(text, rule, scene)` and published labelled
  groups; Harbor added the JS twins (`web/scene_naming.js`,
  `web/engine_render.js`, one fixture for both languages), made
  `compose.js` delegate to them, and switched the picker to the published
  labels. Beacon agreed the generator refills a V3 template's nodes
  through a Python twin; Harbor built it as `tools/workflows/prompt_link.py`,
  with one fixture of input and expected graphs both languages must
  produce (`test_prompt_link.py`, run by `bin\validate.cmd`).
- [ ] **P1 ai** SC18 Pop-up pickers in ST Queue and the nodes
  (December 31, user: "That's not an immediate need"; raised to P1 on
  January 1, 2027, user: "that's a major focus for you"). ST Queue becomes
  a short column of summary rows (Images, Workflows, Engines,
  Adaptations), each with a **Choose…** pop-up, like the Load Image
  node's image picker. Preview becomes a pop-up table. The ST Adaptations
  node opens the same Adaptations pop-up. Proposal and order of work:
  [pop-up pickers](../design/st-comfyui-panels.md#pop-up-pickers-and-adaptation-groups-january-1-2027).
  Part of reviewing the GUI with the user as each slice is used (user: "I
  don't know what a good GUI experience is like until I use it").
  **Progress:** step 1 (the shared pop-up and picker modules, and ST
  Queue's Adaptations pop-up) is installed and checked live on January
  2, 2027, then revised the same day to the user's first cut: one pop-up
  per option and each chosen item on its own line
  ([first cut](../design/st-comfyui-panels.md#pop-up-pickers-and-adaptation-groups-january-1-2027)).
  The user agreed to start and experiment, and will judge the panel shape
  by using it. **Next:** Workflows, Images, Engines and Templates each get
  their own pop-up and line items (step 2). Words in the
  [SC15 source](#sc15-source-verbatim) and under
  [adaptation groups and pop-ups](#adaptation-groups-and-pop-ups).
- [ ] **P1 ai+Beacon** SC21 Adaptation groups (January 1, 2027, user).
  The options are organized into groups: one ST Adaptations node per
  group (Pose, Wardrobe, Scene, Camera, Look, Figure: Beacon's registry
  `groups`, January 2), chained, each with
  its own switch, optionally wrapped in one subgraph (user, January 1:
  "a subgraph can bring them into a single node at the top"). Today's
  Pose-only node becomes the Pose group, and the variant joins the picks
  along the chain, `/` between them (Q-095bbee8af3a-20). Beacon's slot
  registry names the groups and their members;
  Harbor builds the nodes, the panel's group tiles (a row and pop-up per
  option) and the regeneration. Node per group is agreed; on the node,
  each option opens its own pop-up (January 2). **Progress:** Lighting
  is the second option (January 2): it is in the registry (Scene group)
  and the catalogue (12 studio lighting choices), and it has
  its own tile, pop-up and line items in ST Queue. Until the Scene node
  exists, jobs apply it through ST Adaptations' override field
  ([as built](../design/st-comfyui-panels.md#pop-up-pickers-and-adaptation-groups-january-1-2027)).
  Beacon's groups, Wearing and Footwear catalogue, and answers to
  Q-095bbee8af3a-18 to -20 arrived the same day. **Next:** the group
  nodes (Pose, then Wardrobe for the user's Wearing slice, then Scene),
  with Beacon's Wearing contract (footwear defaults, `extra.st_tokens`,
  negatives found by text). Same words as SC18.
- [ ] **P3 ai** SC19 Several poses in one queue (January 1, 2027, user:
  "We'll eventually need to work on the multi-selection of poses in a
  single queue as well"). Pick a top-level pose folder and queue its
  subfolders, specific poses, or both, in one ST Queue run. Today one
  choice per slot is queued from the node, and several choices of a slot
  only from ST Queue's list. Likely shares SC18's pop-up picker.
  **Gate:** the user's go-ahead, and Beacon's pose catalogue grouped into
  folders. Words under [node sizes and layout](#node-sizes-and-layout).
- [ ] **P3 ai** SC20 ST Image Sizer (January 1, 2027, user: "I might
  also eventually want a better image size selector that could also
  allow me to choose a size that's different from the incoming"). A node
  that passes the input image's size by default, with a switch to choose
  another size and its choices behind "show advanced inputs". Existing
  patterns to start from (node types only, checked January 1):
  `ResolutionSelector` (aspect ratio, megapixels, multiple) in
  `ST6_MiniMax_Reel`, `ImageScaleToTotalPixels` in `ST6_MiniMax_Match`,
  `ResizeImageMaskNode` in `ST2_Ideogram_Edit`, and the Qwen engine
  subgraph's `custom_size` switch with width and height. **Gate:** the
  user's go-ahead. Words under
  [node sizes and layout](#node-sizes-and-layout).
- [ ] **P1 ai** SC16 Text-only V2 (December 31, user: "I agree we deal
  with text-only V2 workflow and get one created and it should be aligned
  and I think we have some art to deal with"). A text-to-image graph (no
  image loader, one `SaveImage`) converts to V2 with an ST Filename
  Prefix whose `filename` input stays unlinked, and no folder queue. The
  node names the render from the workflow: the character field, else the
  generated workflow's hero, else the fallback name, with no category or
  image ID ([prefix design](../design/st-filename-prefix.md#text-to-image-workflows)).
  `ST0_Qwen_Text_V2` is the text template (no Qwen21 text master exists,
  so none is planned). The same pass fixed the hero-folder rule (SC13-D20).
  Done December 31: code, tests and the template; the rollout (node
  package to every install, a Sovereign Territories deploy so the 15
  brand workflows convert, the new template pushed) is recorded below the
  [SC16 source](#sc16-source-verbatim). ST Upgrade still refuses a text
  workflow: rebuilding one on `ST0_Qwen_Text_V2` would replace its own
  image size and graph, so hand-made text workflows convert in place
  with `v2_workflows.py inplace` instead. Decided December 31 (user,
  question form; source below the [SC16 source](#sc16-source-verbatim)):
  ST Upgrade must handle text workflows too (SC16b).
- [x] **P1 ai** SC16a Early V2 files (December 31, user): a workflow saved
  before the SC13k rename still has `STPOCLoadImage` and
  `STPOCFilenamePrefix`, which no longer load, and neither ST Upgrade,
  deploy nor `v2_workflows.py` converted it (Harbor checked: the
  converter stopped at "prefix is already linked"). One rename step, run
  first by every route, gives the old types their current names; the
  shared conversion rule then updates the widgets. The old names are
  never registered as node types again. Tests cover each generation: an
  original, a text-only one, an early-POC V2, an older V2 node and a
  current one. Done December 31 (Harbor): `rename_old_nodes` in
  `v2_workflows.py` (run by `plan()` for `copy`/`inplace` and by deploy's
  `as_format`) and `renameOldNodes` in `compose.js` (run first by ST
  Upgrade's plan); type, search name and title are renamed in the graph
  and its subgraphs. Tests: `test_naming.py` (52 passed),
  `upgrade.test.mjs` (passed) and `test_comfy_workflows.py` (166 passed).
- [x] **P1 ai** SC16b ST Upgrade converts a text-to-image workflow in
  place, as `v2_workflows.convert` does (its own size, sampler and prompt
  kept; an ST Filename Prefix with no input and blank fields added, or an
  existing one converted by the shared rule). Other engines' copies are
  not offered for a text workflow. Done December 31 (Harbor): a workflow
  with no image loader and one SaveImage is a text workflow; ST Upgrade
  takes the prefix and preview nodes from `ST0_Qwen_Text_V2` (published as
  `qwenTemplates.text` in the engine choices), links the prefix to the
  saver, leaves `filename` unlinked and keeps the rest of the graph.
  Another engine's row is a conflict ("upgraded in place only"). Tests in
  `upgrade.test.mjs` (fresh, repeat and hard-coded Custom text cases, an
  STPOC image case and the plan rows). Installed December 31:
  `comfy-nodes --apply` (11 installs, `compose.js` and `upgrade.js`) and
  `deploy --templates` (the choices file in every install, and
  `ST0_Qwen_Text_V2` added to the 9 installs that lacked it). Checked in
  the GUI on December 31 (Harbor, Sovereign Test, no render): throwaway
  copies of an STPOC image workflow and a plain text workflow in
  `_custom/zz_upgrade_test` previewed as "2 in place" on Qwen, then
  upgraded with backups under `.sovereign/workflow-backups`. Both came out
  with no STPOC types, the default preset layout and blank optional fields
  (the STPOC file kept its name fallback "Hero"; its hard-coded Custom
  pattern, character and stage were cleared). The folder was then deleted.
- [x] **P1 ai** SC16c Command-line upgrade of a folder (December 31,
  user, question form: "Add it now"): a supported launcher for
  `v2_workflows.py inplace` (preview by default, `--apply` to write, a
  backup first, listed in help and the menu), the command-line twin of
  ST Upgrade for old workflows dropped into a folder in bulk. It uses the
  same shared rule and never touches `_raw`, `_templates` or `_archive`.
  Done December 31 (Harbor): `bin\st-upgrade.cmd -w "WS" [FOLDER ...]
  [--match GLOB] [--verbose] [--apply]` runs `v2_workflows.py upgrade`.
  It finds the install from the workspace name, defaults to every
  hand-made `_` folder, refuses protected or non-`_` folders, and backs
  each file up as ST Upgrade does (the install's
  `.sovereign/workflow-backups/<run>/`, path mirrored from the ComfyUI
  folder, a run name deploy prunes). In help and menu `UW` (preview,
  then asks). Test
  `test_upgrade_does_the_hand_made_folders_backs_up_like_st_upgrade_and_refuses_protected_ones`.
  Previewed on Sovereign Test: 600 workflows in `_custom`, `_dynamic`
  and `_originals`, all already current.
- [ ] **P1 ai+you** SC17 Template versions (December 31, user): support
  at most two active template versions, a default baseline and one
  candidate under test, as set out in the
  [template versions design](../design/workflow-template-versions.md).
  Section [below](#sc17-template-versions).
- [ ] **P1 ai** SC22 ST Resolved Prompt (January 2, 2027, user: "Much
  like we show the resolved filename, we need to show the resolved
  prompt"). A read-only display node on the main canvas shows the prompt
  the engine is given (ST Adaptations' output, with its negative below
  when the engine takes one), and the finished image's workflow keeps it,
  so opening a completed image shows it too
  ([design](../design/st-comfyui-panels.md#resolved-prompt)). Added by the
  shared V3 rule (`link_prompt_nodes`), so the template, generated
  workflows, ST Upgrade and queue-time engine copies all have it.
  **Progress (Harbor, January 2):** node, JS, shared rule in both
  languages, fixtures, V3 template (below ST Resolved Filename) and the
  40 regenerated V3 workflows; tests pass. Installed and deployed; a live
  Pose render filled the field (2,696 characters, with the negative) and
  the saved PNG's workflow holds the same text. **Fix (January 2):**
  reopening that image showed the field empty, for two reasons. The
  frontend saves `widgets_values_named` at queue time and loads from it
  first, so `record()` now writes it too. The widget's `read_only` option
  also dropped a loaded value, so only the textarea is locked now.
  **Next:** a ComfyUI restart by the user, then reopen a new render's
  image. **Open:** ST Resolved Filename is a stock Preview
  as Text, which does not save its text, so a finished image shows it
  empty; it can move to the same kind of node if the user wants. Words in
  the [SC22 and SC23 source](#sc22-and-sc23-source-verbatim).
- [ ] **P3 ai** SC23 Cancel a queue run while it is still adding jobs
  (January 2, 2027, user: "lower priority, but it's something to add at
  some point"). Today ST Queue's **Cancel** stops adding jobs between
  submissions, and the ST Folder Queue node's button shares it
  (`busy.cancel` in `queue_common.js`), but it shows only in the ST Queue
  tab. To decide: a stop on the node and a notice while a run queues,
  and whether cancelling also removes the jobs this run already added to
  ComfyUI's queue (only those, never the rest of the queue). **Gate:**
  the user's go-ahead. Words in the
  [SC22 and SC23 source](#sc22-and-sc23-source-verbatim).
- [ ] **P1 ai+you** SC24 One standard for every adaptation (January 2,
  2027, user: "a consistent approach to how the queue panel and queue
  folder work for each adaptation"). Today Pose is a choice widget on ST
  Adaptations, but Lighting is written into the override field by the ST
  Queue panel (`OVERRIDE_SLOTS` in `adaptation_jobs.js`), because the node
  has no Lighting widget. So ST Folder Queue and a plain Run cannot pick a
  Lighting. **Proposed standard:** every adaptation is a choice widget on
  its group's node; its values are Use current, None (where the section
  may be left out), a catalogue choice, or Custom with free text (the
  user's own wording for that one adaptation). The panel pop-up and the
  node pop-up read and write the same widget, so ST Queue, ST Folder Queue
  and Run give the same result; the override field stays only for extra
  free lines. First step: a real Lighting widget, which retires
  `OVERRIDE_SLOTS`. **Gate:** the user's choice of the standard. Words in
  the [SC24 and SC25 source](#sc24-and-sc25-source-verbatim).
- [ ] **P3 ai+you** SC25 Simple parts and curated items for poses and
  outfits (January 2, 2027, user: "a pose-builder type option to create
  poses"). The 287 poses mix body stance, arms and hands, held props,
  gaze and expression, motion, effects and framing; 184 of them are a
  single sentence, and the 34 studio views are camera views rather than
  poses. To design with Beacon, who owns the data: simple parts (for
  example Stance, Arms and hands, Holding, Head and gaze, Expression,
  Motion, Effect; Framing under Camera) that a builder combines, alongside
  the curated complex items kept as they are. The same split applies to
  outfits (top, bottom, full outfit, footwear, jewelry, accessories).
  Longer term. **Gate:** the user's feedback note and a design agreed
  with Beacon. Words in the
  [SC24 and SC25 source](#sc24-and-sc25-source-verbatim).

## SC13 field-free prefix node

Added December 30 from the
[prefix-field analysis](../analysis/st-comfyui/2026-12-30-prefix-fields.md)
(Harbor, read-only, kept from its git-ignored `tmp\` copy). The rules are
in the [filename prefix design](../design/st-filename-prefix.md); this
section holds the work, the decisions and the user's words. It is a task
in this plan rather than a new plan because it belongs to the same stream,
lead (Harbor) and code (the ST custom node, deploy and ST Upgrade).

**Problem.** ST Upgrade and deploy `convert` write layout `Custom` with a
hard-coded template and leave group, stage and label blank, so
`resolve_prefix` (`tools/workflows/sovereign_territories_nodes/naming.py`) stops with
"Fill in the node's ... field(s)". Generated workflows work only because
deploy pre-populates every field.

**Outcome.** A prefix node that needs no field filled in. Generated
workflows save only their set's group; converted and hand-made ones save
every field blank; a filled field is an override.

**Entry gate.** The user approves this section and the design. No code
changes before that.

**Exit.** Every SC13 box below is done: tests pass, the node is installed
and checked after a ComfyUI restart, every workspace is regenerated and
redeployed with blank fields, the parity report's differences are
accepted by the user, and the migration has run in every install.

### Decisions

| ID | Question | Answer (user, December 30, unless marked) |
| --- | --- | --- |
| SC13-D1 | Where does the group come from? | Generated workflows keep their set's group (the `data/art/_sets/<group>` folder name), written at deploy. Converted, older or blank ones use the workspace name as a lower-case slug with dashes (`sovereign-test`, `viper-ui`), published per install by `comfy-nodes --apply` and deploy, with the install folder's name as the fallback. |
| SC13-D2 | Which inputs are required? | Group is the only field kept, with the `Unknown` and ID fallbacks. Stage, label, character, engine and variant become advanced inputs behind "show advanced inputs", normally blank; a filled one is an override. Regenerated and converted workflows save them empty. The `widgets_values` order stays. |
| SC13-D3 | Default layout? | The "Category and character folders" preset (`DEFAULT_TEMPLATE`), not Custom. Custom starts from it; the `preset_sync.js` edit-to-Custom logic stays. |
| SC13-D4 | How are stage, label and variant known at run time? | From a `workflow.extra.st_source` path stamp added at queue time, on every route: Run, ST Queue, ST Batch and the command-line batch. Engine comes from the prompt's model loader (analysis). |
| SC13-D5 | Where does the variant go? | `{stage}` never holds it; a trailing variant folder is removed from the stage; the hidden append in `workflow_values` is retired. All seven presets name `{variant}` straight after `{stage}` (Variant below engine unchanged), so paths stay the same. An older Custom layout without `{variant}` gets one after `{stage}`; ST Upgrade and convert save it, shown as a preset when it matches. Source: the advanced field, then the path stamp, then nothing. |
| SC13-D6 | Conversion? | One shared rule for ST Upgrade and deploy `convert`. Migrate `_custom`, `_dynamic` and `_originals`; push-only to Viper; never pull workspace-only `_` folders; never touch `_raw`, `_templates` or `_archive`. |
| SC13-D7 | Regeneration and output locations? | Regenerate and redeploy everything with blank fields; a parity check compares full output paths before and after. Locations may change; the user archives old images by hand. |
| SC13-D8 | Should `custom_template` be advanced? | Keep it basic (user, December 30 plan review), because `preset_sync.js` shows the chosen preset's pattern there and editing it is how Custom starts (D3). |
| SC13-D9 | Rename the default preset "Standard"? | No (user, December 30 plan review): keep the current name, which needs no alias for saved workflows. |
| SC13-D10 | A queued prompt with no path stamp (the API or another tool), or a workflow whose path gives no stage (a file at the workflows root, such as `ST Live.json`)? | As recommended (user, December 30 plan review): no stamp falls back to `{category}/{character}/{name}_{Engine}_{id}` with a warning in the node's status output instead of an error; conversion previews list root-level files so the user fills in the stage or moves the file. |
| SC13-D11 | Which engine wins? | The model the workflow loads (user, December 30). A label or workflow name naming another engine gives a status warning so the name can be fixed; the node status always shows the engine, even when the layout has no engine tag. Dropping the engine from workflow filenames is the art open topics' AT30. |
| SC13-D12 | Re-queueing an identical workflow? | No duplicates (user, December 30). Queue-time code adds a cache-key input (the path stamp and the prompt's model names) to the prefix node, which ComfyUI's cache signature includes; `IS_CHANGED` no longer returns NaN. |
| SC13-D13 | Values left out, no stamp, engine mismatch? | Allowed, but always visible (user, December 30): a status note on the node and a listing in the SC13h report, so a missing rule is found. |
| SC13-D14 | Where does the variant come from? | The generator's own rule, `add_output_subsections`, applied to the workflow's neighbours in its folder (same hero and engine word), through one shared module, `tools/naming/prefix_naming.py` (user, December 30: renamed from `st_naming`), which the generator imports and `comfy-nodes` copies into the node package (user, December 30: approved; "Not buried in either the generator or the node package"). Beacon's PV9 (one home per hard-coded vocabulary, in the [V2 prompts plan](2026-12-22-art-workflow-v2-prompts-prototype.md)) can use the same module. |
| SC13-D15 | What is the naming for? | Workflows may share a folder; their outputs never share an output folder (user, December 30). The variant exists to keep them apart; the audit checks that no two workflows resolve to one output folder. Hand-made output never mixes with generated output or with another `_` branch: the stage keeps the `_` root and every folder below it (SC13-D17). |
| SC13-D17 | Is the `_` root part of the output path? | Yes (user, December 30, after the SC13h audit): every folder of a hand-made path, `_` root and uncoded folders included, is the stage; a folder naming the input's character is left out; the label keeps the stage-word rule. A full output path never collides; duplicate workflow names may stay. The saved image's embedded workflow carries the `st_source` stamp, so its origin stays visible. |
| SC13-D16 | Hand-made workflows (`_custom`, `_dynamic`, `_originals`)? | The path and name are the truth; old SaveImage prefixes are not trusted. Underscored name words make one `-` folder, path folders stay folders. A leading folder-name word (`Curated_`) is dropped and an out-of-place engine word moved, by renaming after an audit for duplicates; short names keep the path's stage word; ComfyUI counters are ignored; `9_Heroes`, flattened copies and old uncoded folders stay where they are with outputs following them. Rules in the [prefix design](../design/st-filename-prefix.md#hand-made-and-converted-workflows) (user, December 30). |
| SC13-D18 | Which stage does a name show? | The last stage folder (user, December 30, form): a name need not repeat what its path shows, but the label always shows the LAST stage-coded folder, kept when the name holds its code or word (`0b_Background_Basic`, `Scene` for `5_Scenes`) and added when missing (`Armor_Raven` in `4_Wardrobe` gives `Wardrobe_Armor_Raven`). The SC13k rename drops every leading word the path already shows (`Curated_`, and a hero whose own folder is in the path: `_originals/Drakness/4_Wardrobe/Curated_Drakness_Qwen_Armor_Raven_Stance` gives `Qwen_Armor_Raven_Stance`, variant `Stance`), never the last stage name, and does not write a missing stage into the file name. Hero-style names elsewhere (`9_Heroes`, `_dynamic` copies of generated names) stay. The same principle is AT30's guide for generated short names, re-audited before adoption (`bin\audit.cmd prefix`, AT30 by folder shape). |
| SC13-D19 | What are the ST nodes called? | No "POC" now that they are built for real (user, December 30, form): `STLoadImage` / "ST Load Image", `STFilenamePrefix` / "ST Filename Prefix", preview title "ST Resolved Filename", package and source folder `sovereign_territories_nodes`. Old `STPOC*` types loaded as hidden deprecated aliases until every workspace was migrated; on December 31 the user chose to remove them in the same single pass ("I don't want legacy paths"), so the aliases, the retyping and the old folder's retirement are gone. The floating text is two ComfyUI features, both on in Sovereign Test: the node source badge beside the title shows the package name (`sovereign_territories_nodes`; Settings, Lite Graph, "Node source badge", "Hide built-in"), and hovering the title shows the node's `DESCRIPTION` as a tooltip (Settings, "Enable tooltips"). |
| SC13-D20 | Which folders of a generated workflow's path leave the stage? | Harbor, December 31 (a bug fix found while checking the video workflows): the hero's folder, matched loosely (`corin-tidewalker`, `Corin_Tidewalker` and `CorinTidewalker` are one name), and every deploy folder above it (Angel Primes' `female/Angelica`, Sovereign Territories' `sovereign-territories`). The old rule stripped only an exact first-folder match, so 20,288 Angel Primes, 3,780 Drakn Bound and 3 Sovereign Territories workflows wrote the extra folder into their stage. The fix is in the node only; no workflow is rewritten. Hand-made branches (`_custom`, `_dynamic`, `_originals`) still keep every folder (SC13-D17). |

### Tasks

- [x] **P1 you** SC13a Approve this section and the
  [filename prefix design](../design/st-filename-prefix.md), and answer
  SC13-D8 to SC13-D10. Done December 30: approved, with the three
  recommendations accepted.
- [x] **P1 you** SC13a2 Approve SC13-D14 (the variant from the
  generator's sibling rule, through one shared function) before SC13c
  continues. SC13-D11 to SC13-D13 were answered on December 30. Done
  December 30, with SC13-D15 and SC13-D16.
- [x] **P1 ai** SC13b Node inputs: the default preset as the `layout`
  default; stage, label, character, engine and variant marked advanced
  (first check that the installed frontend supports an `advanced` input
  option; otherwise the web extension groups them); the node description;
  hidden `PROMPT` and `EXTRA_PNGINFO` inputs; the input and
  `widgets_values` order unchanged. Done December 30 (code and fixture
  tests; not yet installed): every install runs frontend 1.61.21 except
  Sovereign Territories (1.59.6), and both have the "show advanced inputs"
  toggle, so no fallback grouping was needed. `IS_CHANGED` returns NaN,
  because ComfyUI's cache cannot see the hidden inputs; re-queueing an
  identical prompt now saves again. That is replaced under SC13-D12 (SC13e).
  The live check is SC13i.
- [x] **P1 ai** SC13c Run-time derivation in `naming.py`: stage, label
  and variant from `st_source`; engine from the prompt's model loader (a
  Python port of `graphEngine`); group from the per-install workspace
  file or the install folder; a filled field always wins. The variant
  rule (SC13-D5): every preset names `{variant}`, the hidden append in
  `workflow_values` is retired, a trailing variant folder is stripped from
  the stage, and an older Custom template gets `/{variant}` after
  `{stage}`. Also update `jobs.py`, which checks for layout `Custom`.
  Progress December 30: implemented and fixture-tested (`derive_source`,
  `prompt_engine`, `workspace_group`, `with_variant`, `without_variant`;
  `jobs.describe` reads the stamp). The "Fill in the node's ... field(s)"
  error is gone: a value still empty is left out of the path with a status
  note. The default template constant also changed in `v2_workflows.py`
  and `web/compose.js`, and the nine `_V2` templates were updated to it
  (the eight twins regenerated with `v2_workflows.py templates --apply`,
  `ST2_Qwen_Edit_V2` by hand). Open: the rule for generated workflows
  (`Hero_Engine_label` names, label without a stage word) waits for the
  SC13h parity report.
  Read-only check, December 30, against Sovereign Test's 3,395 filled
  prefix nodes. The path gives the saved stage and label for every
  generated workflow (no stage word is lost). The own-name variant rule
  gets the variant wrong for 2,349 of them: 2,192 lose it, 144 change and
  13 gain one. Five Drakness `_originals` also save a deeper stage
  (`4_Wardrobe/armor/Raven`) than their path gives. The generator's own
  `add_output_subsections`, applied to each workflow's siblings of the
  same engine in its folder, reproduces all 3,393 saved variants. Still
  to do: move the naming functions into the shared module (SC13-D14,
  with the generator switched to it), the neighbour rule, the engine rule
  (SC13-D11) and the hand-made rules (SC13-D16).
  Progress December 30 (later): the shared module
  `tools/naming/prefix_naming.py` now holds the subsection rule, the
  workflow-name reader and the neighbour rule. The generator imports it,
  and `comfy-nodes` copies it into each node package (not yet installed).
  The node lists the stamped workflow's folder in the install and takes
  the variant by the generator's rule. A collision is a status note. The
  engine comes from the model, with a mismatch note against a label or
  file name; the status always shows the engine. Fixture-tested in
  `test_naming.py`, `test_prefix_naming.py` and `test_batch_queue.py`.
  Still to do: the hand-made rules (SC13-D16), which wait for the SC13h
  audit.
  Done December 31: the hand-made rules are SC13-D17 (the `_` root and
  every hand-made folder in the stage) and SC13-D18 (the last stage
  folder in the label); the hand-made renames run in SC13k.
- [x] **P1 ai** SC13d Publish the workspace name per install from
  `comfy-nodes --apply` and deploy (push-only installs included), beside
  `st-engine-choices.json`, with the slug rule and the missing-file
  fallback. Done December 30 (code and fixture test; not yet installed):
  `publish_workspace_name` writes `st-workspace.json` to each target's
  `user/default` when it changes; `comfy-nodes` previews it without
  `--apply`. Refactored December 31: the published file names and the one
  write-if-changed rule (also used for the repository's `web/engines.js`)
  now live in `tools/workflows/user_files.py` rather than repeated in
  each `comfy_workflows.py` writer.
- [x] **P1 ai** SC13e Path stamp on every queue route: a Run hook for the
  active workflow, ST Queue and ST Batch per job (the source workflow's
  path), and the command-line batch hand-off. Stamp the queued copy only;
  the `ST_TABS` scratch tabs and ST Live keep the job's own stamp.
  Done December 30 (code and fixture tests; not yet installed): every
  route reaches the frontend's `api.queuePrompt`, which `web/stamp_hook.js`
  wraps. It stamps the tab's saved path (an unsaved tab gets none; an
  `ST_TABS` tab keeps its job's stamp). It also adds the undeclared
  `st_key` input (the stamp and the model files) to each prefix node, so
  `IS_CHANGED` is gone (SC13-D12). `readJob`, `composeWith` and the ST
  Queue open-workflow job stamp each job graph; a composed job carries
  its Qwen source's path. The pure logic and its test are `web/stamp.js`
  and `tests/stamp.test.mjs`. The cache behaviour is checked live in SC13i.
- [x] **P1 ai** SC13f One conversion rule for JS (`upgradeWorkflow`,
  compose's `setPrefixFields`) and Python (`v2_workflows.convert`,
  `make_template`, `comfy_workflows.as_format`, `sync_fields`): the
  preset or a normalized template, blank fields (deploy writes a
  generated workflow's set group), 4- and 8-value nodes padded, a node
  added where none exists, and a preview listing what is derived, each
  replaced template and anything not derivable. JS and Python parity
  fixtures.
  Done December 31 (code and fixture tests; not yet installed): the rule
  is `prefix_naming.converted_prefix` and its JS copy `convertedPrefix`,
  both checked against `sovereign_territories_nodes/tests/converted_prefix_cases.json`
  (the cases and the `LAYOUTS` table). A V2 workflow is normalized
  (`v2_workflows.normalize`), a standard one converted, and a V1 workflow
  in ST Upgrade gets the default preset with blank fields; the ST Upgrade
  preview names an added node or a replaced template. Queue-time jobs set
  only the engine field (never saved), and the per-job `withOwnEngine`
  and `nameTemplate` guesses are retired. The `v2_workflows.py`
  `copy`/`inplace` preview prints what each workflow derives and any "!"
  line, and skips `_raw`, `_templates` and `_archive`. Its `--hero` option
  is replaced by `--root` (the install's workflows folder, for the path
  stamp). The nine `_V2` templates were regenerated; only their layout
  name changed (now the default preset).
- [x] **P1 ai** SC13g Tests (synthetic fixtures; list any new test file
  in `bin\validate.cmd`): each preset with and without a variant; a stage
  ending in the variant plus a filled variant field; a filled variant
  beating a different derived one; an older Custom layout; a conversion
  saving the updated layout; the group for a generated workflow (its
  set), a converted one (the workspace name), an override and a missing
  workspace file; derivation cases (Curated, `9_Heroes`, Drakness, a
  root-level file, no stamp); the stamp on each queue route; the shared sibling-variant function
  against the generator's subsections (SC13-D14); an engine mismatch
  warning (SC13-D11); an identical re-queue reusing the cache, and a
  changed path or model re-running it (SC13-D12). Update
  `test_engine_and_variant_are_fields_of_their_own_and_appear_once` to the
  new presets.
  Progress December 30: in `test_naming.py` and `test_batch_queue.py`,
  every case above except the conversion, the generated group and the
  queue routes (those wait for SC13d to SC13f); the named test is updated.
  Progress December 31: the conversion (a saved updated layout, an older
  Custom layout, a literal template replaced) and the generated group
  (deploy keeps the set's group, a hand-made path takes the workspace's)
  are covered by the SC13f tests.
  Done December 31: `tests/queue_routes.test.mjs` (run from
  `test_naming.py`, so `bin\validate.cmd` already covers it) stubs the
  ComfyUI `app` and `api` modules and checks that ST Queue and ST Batch
  stamp each job: an installed workflow with its own path, and a composed
  FireRed job (also ST Queue's edited-open-workflow route) with its Qwen
  source's path, its engine field and the group kept. The Run route and
  the cache key are in `tests/stamp.test.mjs`. The node test adds a filled
  group overriding the workspace name beside the missing-file fallback.
- [x] **P1 ai** SC13h Read-only parity report: for every deployed
  workflow in a workspace, the full resolved output path today against
  the path under the new rules, with every difference listed (counts and
  paths only, in ignored `tmp\`). It also lists every workflow where a
  value is left out of the path, the no-stamp layout is used or the
  engine disagrees with the model (SC13-D13). For hand-made workflows
  (SC13-D16) it also lists: two workflows resolving to one output folder
  (SC13-D15); proposed renames (a leading folder-name word, an engine
  word out of place) and any duplicate names they would create; the
  counts of `9_Heroes`, flattened and old uncoded workflows; and where
  the new path drops folders that the old SaveImage prefix had. It also
  gives the before-and-after view for the art open topics' AT30 rename:
  each generated workflow's current name and path beside its short name
  (no hero, engine or leading stage word) and the output path either way,
  with any duplicate. Run it before regeneration as a preview
  and again after; offer it through an existing launcher's read-only
  option rather than a one-off script.
  Done December 31 as the preview run: `bin\audit.cmd prefix -w WORKSPACE
  [--compare OLD.json]` (`tools/workflows/prefix_audit.py`, tested by
  `test_prefix_audit.py` in `bin\validate.cmd`; report in
  `tmp\prefix-audit\`; changes nothing). Since December 31 `--compare`
  also lists workflows removed or renamed since the old report (with any
  new workflow that now writes the same path) and new ones, so a rename
  or merge cannot drop out of the parity check. Before is the installed node's
  `naming.py` on the saved fields, after is the repository node on the
  converted blank fields with the path stamp. Sovereign Test (3,733
  workflows, 19 skipped in protected folders or the `_static` mirror):
  every generated workflow resolves to the same path as today; the 340
  differences are all hand-made (`_dynamic` 220, `_originals` 73,
  `_custom` 47). No failures, no values left out, no engine mismatches,
  every workflow derivable from its path. For the user (SC13-D15/D16):
  56 output folders are shared, mostly the same workflow copied into
  `_custom/Curated`, `_dynamic` and `_originals`; one rename
  (`Curated_Drakness_Qwen_Armor_Raven_Stance` drops `Curated`, no
  duplicates); 300 hand-made workflows lose old SaveImage folders
  (`_custom`, `Sovereign Females`, `zz_Workflows`); 27 `9_Heroes`, 6
  flattened `_originals` copies, no old uncoded folders. AT30: 3,393 short
  names, no duplicates, 1,359 output paths would change because the label
  gains the stage word (`View_Back` becomes `Studies_View_Back`). The
  audit found a bug, now fixed with a test: the variant strip compared
  case-insensitively and removed a real path folder
  (`0_Edit/enhance` with the variant `Enhance`); it now applies only to a
  filled stage and compares exactly. The 56 shared folders led to SC13-D17
  (the `_` root and every hand-made folder stay in the stage; a folder
  naming the input's character is left out). The re-audit leaves 7 shared
  folders: one `_originals/Drakness/4_Wardrobe` pair with different file
  names, and six `9_Heroes` pairs of different heroes (Drakness beside
  Draknora or Drakneta) that the audit resolves on one Drakness input; each
  runs on its own hero's input, so no output collides. The
  after-regeneration run is part of SC13j. The `4_Wardrobe` pair needs no
  new rule (user, December 30): the SC13k rename drops both leading words
  its path already shows (`Curated_` and `Drakness_`, SC13-D18), so
  `Qwen_Armor_Raven_Stance` beside `Qwen_Armor_Raven` gets the neighbour
  variant `Stance` and its own `…/4_Wardrobe/Stance/qwen/` folder, label
  `Wardrobe_Armor_Raven_Stance`; checked with `derive_workflow`. The audit
  now proposes 6 renames (the `4_Wardrobe` pair and four `5_Scenes`
  names), no duplicates. Its AT30 view uses the same principle for
  generated short names (no hero or engine, no leading word the folders
  above already show, the own folder's name kept) and lists examples per
  folder shape: 3,393 short names, 0 duplicates, 0 output collisions,
  2,912 output paths change. To re-assess at AT30: `3_Footwear/*/prime`
  files all read `Footwear_Prime`, `4_Outfits/celestial/covered/...`
  loses `Celestial_Covered` from the file name, and the added stage word
  is the folder's plural (`Layers_`, `Outfits_`, `Scenes_`).
- [x] **P1 you** SC13i Restart the ComfyUI installs after `comfy-nodes
  --apply` and check the node in Sovereign Test (blank fields resolve, the
  advanced toggle hides the optional inputs). Never cancel the Sovereign
  Test queue. Done December 30: with "show advanced inputs" off and the
  default layout, `_custom/Curated/0_Edit/0b_Background/0b_Background_Basic`
  saved to `sovereign-test/Sisters/Draknira/_custom/Curated/0_Edit/0b_Background/Basic/qwen/`
  (group, category, character, stage, variant and engine all derived), and
  two back-to-back runs gave two images. The workflow's old literal Custom
  template was wrong until the layout was switched by hand; SC13k's
  conversion resets such templates.
- [x] **P1 ai** SC13m Drop "POC" from the ST nodes before SC13j, so
  regeneration writes the final names once (SC13-D19). Node types
  `STLoadImage` ("ST Load Image") and `STFilenamePrefix` ("ST Filename
  Prefix"); the generator's Preview as Text title "ST Resolved Filename";
  installed package `sovereign_territories_nodes`, with `comfy-nodes
  --apply` moving the old `st_filename_naming_poc` folder into the
  install's backup; source folder `tools/workflows/sovereign_territories_nodes`
  holding the node README and prototype notes. The old `STPOC*` types stay
  loadable as hidden, deprecated aliases; deploy, convert and ST Upgrade
  write the new types. The aliases stay until every workspace is migrated
  (SC13j and SC13k in each install) and the user accepts it.
  Implemented and fixture-tested December 30: aliases subclass the new
  nodes with `DEPRECATED`; reading code treats both names alike
  (`v2_workflows.OLD_TYPES`, the `compose.js` copy); the shared `normalize`
  and every composed or upgraded job retype old nodes and titles; deploy
  refuses until `nodes --apply` has retired the old folder; the nine V2
  templates were rebuilt (types and titles only). Installed in Sovereign
  Test December 31 (old folder retired); the browser check after a
  restart is pending.
  Done December 31, after every install was migrated (SC13j, SC13k) and
  the user chose a single pass ("I don't want legacy paths"): the
  `STPOC*` aliases, `OLD_TYPES`/`OLD_TITLES` and the retyping (Python and
  `compose.js`), and `comfy-nodes`' retirement of `st_filename_naming_poc`
  were removed with their tests; `comfy-nodes --apply` updated the
  package in all 12 installs. A workflow still saved under an old name
  (another machine's install, say) no longer loads and must be converted
  from a migrated copy. Tests: 53 node, 10 JS, 227 workflows and 47
  likeness passed.
- [x] **P1 ai+you** SC13j Regenerate and redeploy every workspace with
  blank fields (generated workflows keep their group), re-run the parity
  report and have the user accept the differences. The user archives
  older images by hand.
  Progress December 31 (Sovereign Test): `bin\make.cmd --dry-run` found
  nothing to regenerate (40,402 unchanged), so the step is the redeploy.
  `comfy-nodes --apply` installed `sovereign_territories_nodes` and retired
  `st_filename_naming_poc` (backed up); `deploy --all` converted 3,393
  generated workflows to blank fields (group kept, new node types and
  titles); the nine `_V2` templates were replaced after a backup (they held
  the older Custom layout without `{variant}`). `_templates/ST0_Qwen_Text`
  was left as installed: it differs from the repository (its prefix reads
  `Draknara/scenes/Draknara_Qwen_Scene_Signature`), for the user to keep or
  replace. Parity: `bin\audit.cmd prefix --compare` against the
  before-deploy report lists 0 changed output paths; before the deploy
  every generated workflow already resolved to its saved path, and the
  340 hand-made differences are SC13-D17's (SC13k). The audit now compares
  a blank-field generated workflow on its own hero's input (Sarazin,
  Nizaras; Female and Male stay generic), as deploy's old character field
  did; without it, 1,742 paths showed the sample's Drakness. Still to do:
  the other installs (preview, close their ComfyUI tabs, apply) and the
  user's acceptance.
  Previews December 31 (dry runs only, nothing applied): every other V2
  install needs the 27 node changes (install the package, retire
  `st_filename_naming_poc`), and in each the nine `_V2` templates show as
  "differs" (replace after a backup). Deploy would update: Sovereign
  Territories 3, Drakness 1,452, Angel Primes 20,288, Sovereign Females
  1,516, Sovereign Males 390, Drakn Sisters 14,407, Drakn Bound 3,780,
  Viper UI 1,516, Viper VUI 1,516, ComfyUI 1,516. Sovereign Dawn Series
  (not V2) is aligned (174). Per install, after the user closes its
  ComfyUI tabs: `bin\comfy-nodes.cmd -w WS --apply`,
  `bin\deploy.cmd --all -w WS`, replace the `_V2` templates, run SC13k's
  `inplace` on its `_` branches, then `pull` (not for push-only Viper),
  the audit `--compare`, and a restart.
  Done December 31 (user: "I accept", "Approve the installs for all"):
  `_templates/ST0_Qwen_Text` was replaced. Each other install ran, in
  order: a baseline prefix audit, `comfy-nodes --apply`, `deploy --all`,
  the nine `_V2` templates replaced after a backup, SC13k's `inplace
  --apply` on its `_` branches, `pull` (not Viper) and the audit
  `--compare`. Every install's compare lists 0 changed, 0 removed and 0
  new output paths. Deployed: Sovereign Territories 3, Sovereign Males
  390, Drakn Bound 3,780, Sovereign Females 1,516, ComfyUI 1,516,
  Drakness 1,452, Viper VUI 1,516, Viper UI 1,516, Drakn Sisters 14,407,
  Angel Primes 20,288. Sovereign Dawn Series (not V2) got the new
  package only. The audit no longer stops on a generated workflow
  without a prefix node (Sovereign Territories' 15 text-only brand
  workflows; fixture-tested). A final scan (outside `_raw` and
  `_archive`) found no `STPOC` type, no "ST POC" title and no old
  package in any install. Each install needs a restart with its tabs
  closed (SC13n).
- [x] **P1 ai+you** SC13k One-off migration with the shared rule: preview,
  back up, then convert `_custom`, `_dynamic` and `_originals` in place in
  each install, including adding nodes to standard `_originals` workflows
  and fixing the two Curated save-prefix slips (`0b_Background_Custom_Bare`
  and `0c_Cleanup_Custom_Bare`). Renames from the SC13h audit (SC13-D16)
  run only after the user accepts its list. Viper is push-only; no workspace-only `_`
  folder is pulled; `_custom` reaches the repository only through `pull`
  for non-push-only workspaces; `_raw`, `_templates` and `_archive` are
  never touched. Reports never copy prompts or workflows.
  Progress December 31 (Sovereign Test): `v2_workflows.py inplace` on
  `_custom`, `_dynamic` and `_originals` (preview, then `--apply` with a
  backup of all 340 files in the install's
  `.sovereign\workflow-backups\20261230-233547-sc13k`): 41 standard
  `_originals` workflows gained the nodes and 299 prefix nodes were
  normalized (blank fields, the default layout, new types); every
  literal Custom template was replaced, so the two Curated slips now
  resolve from their paths (`…/0b_Background/Custom-Bare/qwen/`,
  `…/0c_Cleanup/Custom-Bare/qwen/`). The audit's `--compare` lists 0
  changed output paths: the new paths are the SC13h after-paths.
  `pull -w "Sovereign Test"` brought the 47 converted `_custom` workflows
  into the repository. Still to do: the other installs and the renames
  after the user accepts the six-name list.
  Done December 31: the user accepted the list and the six
  `_originals/Drakness` renames were applied. `inplace --apply` ran on
  every other install's `_` branches (never `_raw`, `_templates` or
  `_archive`; backups in each `.sovereign\workflow-backups\`):
  Sovereign Females 1, ComfyUI 1, Drakness 37, Drakn Sisters 21, Angel
  Primes 41 (2 skipped), Viper VUI 97 `_originals`, Viper UI `_dynamic`
  468 normalized, `_originals` 49 converted and 187 normalized,
  `_testing` 8. `pull` brought the converted `_custom` workflows into
  the repository (Viper is push-only). Sovereign Test's SC13k conversion
  (December 30) predated the SC13m rename, so 495 of its `_dynamic` (388)
  and `_originals` (107) workflows still had `STPOC` types. In the same
  single rollout pass, before the aliases were removed, they were retyped
  to the new names (backup `20261231-sc13m-retype`), with 0 changed output
  paths. Every workflow got the new names once; no install kept a legacy
  alias period. A final scan of all 12 installs, outside `_raw` and
  `_archive`, found no `STPOC` type, `ST POC` title or old package name.
- [ ] **P1 you** SC13n Restart each ComfyUI install with its workflow tabs
  closed, then reload from disk and check that ST nodes load with no
  missing-node warning.
- [x] **P2 ai** SC13l Update the as-built documents once delivered: the
  [ST nodes README](../../tools/workflows/sovereign_territories_nodes/README.md)
  (fields, `{variant}`, layouts), [workflows/README.md](../../workflows/README.md)
  (the `"v2"` row, "Fill in the prefix node's group, stage and label",
  hand-made composition), the [panels design](../design/st-comfyui-panels.md)
  and the [base sets design](../design/art-base-sets.md) (deploy derives
  V2); mark the [filename prefix design](../design/st-filename-prefix.md)
  as built.
  Done December 31: all five documents describe the built node (blank
  fields, the path stamp, the `_` branch staying in the stage, the
  neighbour variant rule). The README examples were computed with the
  real resolver against Sovereign Test's workflows folder; the hand-made
  one matches the path the user saw in the browser
  (`…/_custom/Curated/0_Edit/0b_Background/Basic/qwen/`). The rollout
  to the other installs stays with SC13j and SC13k.

### Sources (verbatim)

From the [prefix-field analysis](../analysis/st-comfyui/2026-12-30-prefix-fields.md),
all December 30, 2026, in the order they were given:

Target state:

> Ideally an upgrade eliminates all hard-coding that might have existed if it's present and in the cases where the workflow was much older, we need to handle that as well.  Ideally non of the fields need to be pre-populated into the prefix node at either generation time, conversion time or run-time.  That's the ideal state - but I understand if there are exceptions and we'd need to handle that somehow in the conversion and require certain things to be populated there IF we mush pre-populate some things we can't determine at runtime of the custom node.

Where the group comes from:

> Let's think about where the group comes from today - during generation we do pull things like sovereign-female or sovereign-test or drakness as the group name when the generation happens - where does that come from?  Isn't it the name of the _set being deployed?  The other option with group is a fallback that uses the workspace name (lower case) with dashes instead of spaces - so in ViperUI workspace we'd fall back to viperui as the group name when converting older workflows?  At least it's something to derive from if we don't already know it - like at generation time.  So maybe there are times when it' ok to pre-populate it like when Sovereign Test has multiple deployments or Drakness only get's that character.  We'd want an approach that handles all 3 different cases.  How does that change the plans

Group decision:

> Yes, the curated is for females - but that workspace is sovereign test - so a conversion would use that.  Only the Female pre-generated ones would use sovereign-females since that's know when deploying them and they are pre-generated with that already.  So, it feels like maybe group does need to be pre-generated in some cases and if blank from an older one, we use the workspace name rule.

Node layout: basic and advanced inputs:

> Is group the only required field then now?  And potentially we need fallback things like Unknown and id ... but other values are optional.  We'll want to add in a note or something in the GUI to organize them by required fields and have the "show advanced inputs" where the optional fields would then be exposed.  So some additional work on the custom node.  That will make it more clear in how things are organized on the custom node and in reality, I likely never would use the advanced inputs and they'd always be blank - and in existing cases where we pre-generate and populate those items we'd remove that and go with all the dynamic parsing.  Make sense?

Variant placed once:

> Is there also logic to handle if the variant is inserted into the folder structure somewhere that it's not part of the {stage} so we don't double dip on that value?

Variant always separate from stage:

> Great - we'll just have to make sure we cover this when we re-generate everything and make all those fields blank so it's all handled dynamically and the rules are appropriate.  If that means we should always split out {variant} from the {stage} as the rule at runtime we can do that - but that may also mean we need to re-do all the pre-selected items to include {variant} where it would have shown up in {stage} already.  If that makes sense.  Then we eliminate the change of duplication consistently and that a conversion would also handle that as well.  If that makes sense.

Output locations may change:

> Yes, it's ok for new images to change locations - I'll be clearing our and archiving older images as we get started, so if things change locations based on these rules it's fine.  I'll deal with that manually.

Default layout:

> If you look at the drop-down selections I believe the current custom node aligns to one of the pre-selected items and I've tested many in sovereign test and what I was wanting was one that aligned to B:\Comfy-Desktop\ComfyUI-Outputs\Sovereign Test\sovereign-females\Models\lora_cross\4_Wardrobe\showcase\celestial\Skin-Ascended\firered as the default - and instead of pre-selecting custom, we should be using a standard one and custom should match that as a starting point for me to pick from.  I also think we have logic if I pre-select any and then update it, it becomes custom - but if that's not there, that's more work to add to the plan.

Workspace-only folders:

> Yes, I have many _ directories that are workspace only files to never be copied back to the repo ... that's all part of our agreement if I write things that I don't want stored back.  Only a few areas can be pulled back to the repo.

The user's request to turn the analysis into this plan (chat, December 30,
2026):

> Resume on Harbor. Beacon merged work/sandbox-rebase-acceptance into main and started a new branch for the next phase (V3: PV1–PV6, SC1–SC11). Before doing anything:
>
> 1. Pull or fetch so you're up to date. Confirm the current branch and revision, that the worktree is clean apart from ignored files, and that no likeness or ComfyUI batch process is running.
> 2. Read docs/STATUS.md, docs/plans/README.md (the planning agreement), docs/plans/2026-12-30-st-comfyui-tools.md, docs/design/st-comfyui-panels.md and the collab thread docs/collab/2026-12-22-harbor-beacon-sync/README.md. Wait for the Beacon prompt I'll paste next before starting any V3 work.
>
> First task: turn the prefix-field analysis into a plan. It's currently more urgent than the other next-phase priorities. Start from tmp\st-upgrade-prefix-fields-analysis.md. That file is git-ignored, only exists on Harbor, and is the full source. Follow the planning agreement to decide between a new dated plan in docs/plans and a task in the ST ComfyUI tools plan. Put durable design rules in docs/design/st-comfyui-panels.md, or in a design doc for the prefix node, rather than only in the plan. Keep all my verbatim quotes from the analysis in the plan's source section. Then run cmd /c bin\todo.cmd, and run cmd /c bin\check.cmd with .venv-processing\Scripts on PATH. Ask before committing or pushing. Don't change any code until I approve the plan.
>
> What the plan must cover (all of it was decided with me on 2026-12-30):
>
> - Problem: ST Upgrade and deploy convert write layout "Custom" with a hard-coded template, and they leave group, stage and label blank. resolve_prefix (filename_node/naming.py) then fails with "Fill in the node's … field(s)". Generated workflows pre-populate every field. Goal: a prefix node that needs no fields filled in.
> - Group: generated workflows keep their set's group (the data/art/_sets/&lt;group&gt; folder name), written at deploy. Converted, older or blank workflows use the workspace name as a lowercase slug with dashes. For example, Curated in Sovereign Test gives sovereign-test, and Viper UI gives viper-ui. This is published per install by comfy-nodes --apply/deploy, with the install folder name as the fallback.
> - Required versus optional inputs: group is the only field we keep, along with the "Unknown" and id fallbacks. Stage, label, character, engine and variant become advanced inputs behind "show advanced inputs", normally blank. A filled field is an override. Regenerated and converted workflows save them empty. Keep the widgets_values order.
> - Default layout: use the "Category and character folders" preset (DEFAULT_TEMPLATE) instead of Custom. Custom starts from it. The existing preset_sync.js logic, where editing the pattern switches to Custom, stays.
> - Run-time derivation: stage, label and variant are worked out from a workflow.extra.st_source path stamp added at queue time. Every queue route needs it: Run, ST Queue, ST Batch and the command-line batch.
> - Variant rule: {stage} never holds the variant, and a trailing variant folder is removed from the stage. The hidden "add the variant to the stage" step in workflow_values is retired. All seven presets get an explicit {variant} right after {stage} (Variant below engine is unchanged), so output paths stay the same. An older Custom layout without {variant} gets one inserted after {stage}. ST Upgrade and convert save the updated layout, and it shows as the preset when it matches. The variant comes from the advanced field first, then the path stamp, then nothing (no folder).
> - One shared conversion rule for ST Upgrade and deploy convert. Migrate _custom, _dynamic and _originals. Push-only to Viper. Never pull workspace-only _ folders, and never touch _raw, _templates or _archive.
> - Regeneration: regenerate and redeploy everything with blank fields. A parity check compares full output paths before and after. Output locations may change; I'll archive old images by hand.
> - Tests: each preset with and without a variant; a stage ending in the variant plus a filled variant field; a filled variant taking priority over the derived one; an older Custom layout; a conversion saving the updated layout. Update test_engine_and_variant_are_fields_of_their_own_and_appear_once.
>
> Standing rules: merge, never rebase. No Production changes. Never cancel the Sovereign Test queue. Record my messages verbatim in the owning plan.

(`<group>` is written as an HTML entity so it renders; the text is
otherwise as typed.)

And the follow-up in the same session:

> If we also need to update the main design documentation around the st comfyui documents for this plan we should do that as well.  If you haven't already considered that.  The tmp document was the analysis we did not commit to the repo so we should also get that into docs/analysis to keep it.

The user's next message relayed Beacon's branch-start prompt (chat,
December 30, 2026):

> Here's from Beacon - "You are Harbor. PR #3 is merged into main (merge commit 8bb620f1a9). The new branch is work/art-base-sets-phase-1a: fetch it and check it out, after confirming your worktree is clean and no deploy is running.
>
> Start by reading docs/STATUS.md, docs/plans/README.md and the generated docs/todo.md. Then read your plan, docs/plans/2026-12-30-st-comfyui-tools.md (SC1-SC12, holding until I choose).
>
> First task: close out the older collaboration threads under docs/collab.
> - For each thread, confirm every question you asked or own is answered, or move it into its canonical plan.
> - Follow the new archive rule in docs/collab/README.md: move a resolved thread's whole folder to docs/collab/_archive/completed/ or superseded/ with git mv, create docs/collab/_archive/README.md as the index, and fix the links.
> - Leave a thread in place if any of Beacon's questions in it are still open, and ask Beacon in docs/collab/2026-12-22-harbor-beacon-sync.
> - The handoff archive (docs/handoffs/_archive/) shows the pattern.
>
> Then propose which SC tasks to start, in what order. Don't start them until I choose.
>
> Two notes:
> - ComfyUI restores open workflow tabs from its own browser storage, and auto-save can write a stale tab over a freshly deployed workflow. Close tabs before deploying, and reload from disk afterwards.
> - No Production changes and no renders. Commit and push routine completed work as usual."  We can get started after this and we will first fix the prefix issues.

The closeout is in the
[sync thread](../collab/2026-12-22-harbor-beacon-sync/messages/20261230T195500Z-agent-095bbee8af3a-collab-closeout.md).
Harbor proposed the order SC13, SC11, SC1, SC3, SC4, SC2, SC7/SC8, with
SC5 and SC9 at the user's decision and SC6, SC10 and SC12 later. The user
answered through the question form: "As proposed: SC11, SC1, SC3, SC4,
SC2, SC7/SC8", and start SC13 now (yes).

After SC13b and SC13c were coded, Harbor asked about the edge rules it had
chosen (chat form, December 30, 2026). The user's answers, verbatim:

- Read the path only when stage or label is blank: yes.
- Use the model's engine only when the layout shows the engine:

  > I think it should always at least show the engine in the preview node

- An engine name at the start of a filled label wins:

  > No, if the label is wrong as it was a copy-and-paste error we should fix it and ultimately figure out how to fix the actual filename of the workflow.  That's where I am eventually thinking we may not want the engine in the filename and always rely on looking it up from what model is used.

- An empty stage is left out of the path:

  > Yes, but we'll want to understand where this may happen as it may then put the output in a totally wrong spot.

- Generated names get no stage word in the label:

  > I'm concerned about this if we're losing a valid piece of traceablily in the name.  So, if this is happening I'd want to know so we don't drop pieces by accident

- Short layout when there is no path stamp:

  > Yes, but again, I'd want to understand when these things are happening as it's likely that we might have missed a rule that we do need to put in place.

- Always save a new image when re-queued:

  > Yes, if this is how the normal runs work when running and re-running things.  We don't need thousands of duplicates around if we aren't actually making different images.  So, I guess I don't understand the consequences of this.

- Next steps: SC13d, SC13e, SC13f, then pause for the install.
- Save the preset name in templates and converted workflows:

  > Yes, assuming that's the one that matched my approved example of what I wanted it to be when I pasted the example.  I can get that again if it's not documented

- Anything else:

  > Just want to make sure that we're not dropping important details and mis-representing what the standards should be and even if we have older items we would try to align them as best as possible so that stage, variant and others are present and in the right spot - especially if the output selected has those values.

The user then pasted the example output folder again:

> B:\Comfy-Desktop\ComfyUI-Outputs\Sovereign Test\sovereign-females\Models\lora_cross\4_Wardrobe\showcase\celestial\Skin-Ascended\firered

Harbor reported the variant mismatch and asked how generated and converted
workflows should keep values the path cannot give. The user's answers,
verbatim:

- How to keep values the path can't give:

  > There is logic missing in how it's determined that is already in the generator that pre-populated those fields, so we need to ensure we find out that logic and how it worked so it's the same in the generator as what we're trying to parse out in the custom node.  So needs research.

- Use a cache key instead of always re-saving:

  > Yes, assuming this is the right and most efficient way.

- Engine: the model wins and a mismatch warns: yes.
- Anything else:

  > Again, we need to ensure that how the logic was working on the generator to pre-populate fields is the same as the logic we're trying to rebuild in the client and ideally there is only a single set of parsing functions being used between them.  If we ever want to put it back into the generator, but the purpose of this work is to get to a point where it's fully dynamic, but matches how the rules were done previous and not lose stage or variants due to mis-matches in how we setup the plans.  Hope that hammers home the point about consistency in how things should be working.

Then, in chat:

> If finding that parsing raises new questions, stop and ask me what is different - as I may have overlooked some things that were important that we did solve at one point nithe past with the generator logic.

Harbor described the generator's sibling rule and asked about its edge
cases. The user's answers, verbatim:

- Neighbours that count: only files named `<Hero>_<Engine>_...` for the
  same hero and engine.
- Leftover generated workflows:

  > The deploy should give the option to remove stale files as part already, so we'd just want to make sure we retain alignment and if it doesn't work how we need we circle back and discuss it again.

- Hand-made and converted workflows:

  > So, I thought that part of the search was also looking for things that match the path like /armor/ after the engine so Qwen/Armor_Raven was broken out to B:\Comfy-Desktop\ComfyUI-Outputs\Sovereign Test\drakn-sisters\Sisters\Drakness\4_Wardrobe\armor\Raven\qwen.  I'm pretty sure there was logic that handled those aspects to get Raven into the path.  Or am I mis-understanding the logic we've been using.

- Generator rules to check are kept:

  > If you're finding places where we still have gaps or mis-matches on what was in the generator or in hand-crafted _custom, _dynamic or any _ that will be converted and wasn't generated should be discussed.  I have a variety of things that weren't convereted in various workspaces that are still old and originals we do need to make sure are updated and properly named during converstion - either in place or replacing existing files where the names need to be adjusted to support the standard or we need to also support the standards by using the path when the filename doesn't fully include everything.
  > I thought that some of that was already there, but maybe it was missed of the text fields were populated and the filename didn't include them - probably my _dynamic ones in Sovereign Test have that mis-alignment as the assumption I was making was that we could (nor decide yet) but we could remove things like Edit_ in from of the workflow filename and the output would still end up in 0_Edit since it's part of the path of the workflow.

- Approve SC13-D14:

  > Yes, wherever is the best place to keep the share code is what we need to establish so that it's in a single source file and used by both.  Not buried in either the generator or the node package (unless that's the only place it can be). If that also makes sense.

Harbor reported the Raven trace (the old logic read the SaveImage prefix)
and a read-only survey of hand-made workflows, and asked about each kind
of difference. The user's answers, verbatim:

- Multi-word variants:

  > So if the name is Bare_Figure it would be Bare-Figure, if the path is Celestial/Skin then it's Celestial/Skin ... so the folder separator is a hint to keep it under sub-folders and the Bare_Figure was just a Bare-Figure folder.  The logic to detect the base filename and _3QG, _Crouch to get the variant should also take place.  If it's a single workflow in a subdirectory then it was less important.  The whole point of the subdirectories was to try and keep the output from multiple workflows ending up in the same subdirectory together.  That's the entire point of the patterns we're trying to implement and what the variant was for.
  > I know that it was patchwork and we're unwraveling the rules - but as you audit things and check gaps - that's the problem we're trying to solve and the guidance.  Workflows can all be in the same directory together (simple for selecting in the GUI) but their outputs should not all end up in the same subfolder just with different filenames.  That's how it was a long time ago and that's what I did not like.  So the guiding principle in how we're coming up with the prefix names is to solve that.

- A leading `Curated_` in filenames:

  > I'll want to see an audit of where this all happens - I think it's a good thing, but there may then be cases where we end up with workflow names that are exactly the same but in different directories - but the key is that the output directories and filenames carry the important details in the filename, meta data in the file and the directory structure.

- Engine word not second in the name: rename at conversion to
  `<Hero>_<Engine>_<words>`.
- ComfyUI counters in workflow names: the parser ignores a trailing
  `_NNNNN_` counter.
- Names without hero or engine:

  > I like that idea for sure - on the workflows, but again want to see an audit to make sure we don't end up with duplicate names in doing so - but that's the idea I was going with and both the pre-generated and upgraded (via the ST Upgrade panel) would need to be consistent in enforcing the rules.  There's also probably major mis-matches in the output filenames from hand crafted files because I was too lazy to change things in the workflow when I was doing the work.  During this process and ST Upgrade for them we'll get it all fixed and consistent.

- The SaveImage prefix holds folders the path doesn't:

  > In the cases where I have them in specific directories like 9_Heroes it was to keep that separate as that is a fully original and custom workflow and never generated, so the 9_Heroes was a way to keep it from being confused with any generated files.  So, we can audit and tell me just how many of those are and most likely we leave them where they are and adjust their outputs so it then uses their current location and the rules we're establishing, so whatever is in the saveimage prefix today is likely wrong.  Just more cases where I was lazy about the prefix since it was all manual work

- Lowercase stage folders without codes:

  > Some of those very old Shots were taken long ago and I would just leave them where they are and just apply the new rules and audit ones that might have issues.  We restructured things after those Shots were taken and most likely I will actually be removing them at some point in the clean-up.  I'll need to test them and see why I wanted them in the first place - but most likely that need has passed and they are deprecated now.

- Shared code location as described: yes.
- Anything missed:

  > Just apply deep thinking to all my responses as there is a lot to think about and Beacon is working on some additional things coming your way soon.  So we need to get this right and working properly and not make a tangle web of logic, but try to handle the edge cases in a way that attempts to keep things in alignment.  Hope you can take care of all the things I had to say.

Harbor proposed extending the folder rule to short names without hero or
engine (for example `0b_Background_Basic`). The user's answer, verbatim:

> On the inference - I would want _Basic and _Bust to be the variants as there is a 0_Background.json as the main workflow and those others should be in subdirectories.  I assume that's what you means, but it should apply as well.  Those were the attempts at what I thought a super-short name could be without specifying the previous directories or the engine.  Which if I like that - would turn into the standard so that we don't even have Qwen in the default genreated workflows or need to switch it to Qwen21 if/when I make that call to do so.  That said, the output files carry the additional pieces as necessary from the path and engine as specified by the prefix node template/label choice.   Another things, I might have mis-understood the caching aspect - was that on the input image selected or the output image?  Just want to make sure I truly understand the caching aspect and what we're trying to achieve.

After Harbor explained the short-name outputs and the cache key, the user
replied (output organization for swappable selections is the art open
topics' AT31):

> That example with 0b_Background is how I am thinking many places with pre-genreated workflows would look like.  As we get to more dynamic work that Beacon is laying out - we might reduce the number of pre-generated workflows, but then the logic will have to pivot in some way based on the selections made - like poses, backgrounds and such.  But we'll build on that later on when we get there.  It's too difficult to plan that until we get to a point where I start to see the combinations and the output and then want to decide how to organize the output with the "swappable" pieces of the workflow.
> Also - let's call the shared module prefix_naming instead of st_naming - the st_ was just a short-cut for things in the ST panels and GUI but as we standardize on them, we need to make the .py filenames meaningful and not too short or pointed.

While the shared module was being built, the user raised the timing of
the workflow rename (the art open topics' AT30):

> As we do this, I know it'll impact a lot of generated files - so we'll need to decide on when is the right time to address things like changing the workflow names and dropping the engine and leading directories Edit_ etc... from the workflows.  That might be a fast follower to this work since we're going to need to bite that off sooner or later.  That means we'll want a before and after view of how the entire generation and renaming of files will work and yes, we'll lose some git history - but maybe we can handle that differently.  That's not a blocker to making the right long term decision on the workflow file names since we have more advanced capabilities than we had when we first started and decisions we made many months ago for the generator before I knew anything about how ComfyUI worked and long before our ST Panels and ST prefix node automation.

After the SC13h audit, the user asked why the `_` root was not in the
output path (now SC13-D17):

> I restarted comfyui and the insession browser is refreshed.  But back onto the ones in the _custom, _dynamic, etc.... why isn't the first part of their full path _custom for example used in the output location or path somewhere?  Maybe I missed something in the entire process as I thought that should be in where stage is after character like 0_Edit, etc... or is something more hard-wired to having it be a well known stage phase?
> Because when working with hand curated, there won't always be a phase directly and the logic shouldn't be as hard wired to that.  We should discuss more about the logic that pulls the path and what it uses for stage - because ultimately I don't want the output from _custom, _dynamic or _xxxx ever mixed with eachother - each one is a branch of copies of same ones and sometimes they are old and sometimes I mess with prompts or other things.
> So - even if my pre-existing output didn't always have that into the prefix - that's why I was working on this dynamic approach so I didn't have to remember to fix them all up by hand and if I moved them into a new _ folder they'd automatically pickup that part of the path into their output.
> The category and group character are fine as they are part of that - under the character I expected separation in using my standard approach or anywhere I wanted the stage to be used.

The user's answers in the chat form, verbatim. The `_` root form:

> With the underscores - that's my way to remember they are my own hand curated ones

Folders below the root (the option chosen: drop a folder that repeats the
hero name):

> drop_hero

The label's stage word:

> You can drop the stage folders if they are in an older workflow name - that rule is still fine so we get them consistent.  As you can see in some cases I copied things in a haste and will eventually clean them up from a directory structure - now that we're getting more firmly in place.  But the filename aspect can remain same sort of rules to get things consistent and removing engine in the filename if it was there from older ones as well - during the upgrade/conversion.

Notes:

> Glad we caught this early and why I wanted the audit and now a re-audit.  It'll be fine to have some duplicate workflow names as long as the output doesn't collide - that's primary key.  Secondary is making sure I don't mix the output from hand curated up with a generated one - and the _ directories will be the key pattern.  It's possible that in certain cases - I may use a hand curated one to force things into a final scene or effects or something, but that's why we want the filenames to align and we want the meta-data to be stored so that if I look at an image I will know if it was from generated workflows pre/dynamic or from a hand-curated one.

After the re-audit, on the shared `_originals/Drakness/4_Wardrobe` folder:

> I'll take the one collision in Drakness/4_Wardrobe - but what are the two files there and let's think about a rule to use if one makes sense - if not, then I just live with renaming things so that the other rules we have will apply.  That's not a primary use case, but it did happen so just want to re-asse it.

The user's form answer (rule), with the move declined:

> During a rename - it would drop both Curated_Drakness and Drakness from those files - correct, since both are part of the stage path already - so then the other rule would apply and _Stance would be the variant - is that correct in how it will work after I upgrade them with the convert?

On keeping the last part of the stage in names (SC13-D18):

> Oh - I would have thought that when dropping portions of the prefix in a workflow name the rule should be more general, but I guess we also don't want to remove the 0b_Background - what we were hoping to keep in the rule was the last portion of the stage name - just so I knew what stage it was ... that's why I left the 0b_Background in the names even thought that is duplicated - so if the last part of the stage name is not there in a custom one - we should figure out how to handle that.

The user's form answers: label rule `last` (use the last coded folder; add its word only when the name lacks its code or word), hero-style names `leave` (the stage folder is already in the output path), rename rule `drop_repeats` (drop every leading word a path folder or collection repeats; never the last stage name; the label adds a missing stage word).

On the generated sets (AT30):

> I definitely will want to audit how the entire series of directories for the generated art will work when we get to this rule.  It's important to have a guiding principle now, but we also need to re-assess it as we go and make sure it's going to be fine.  Unless you can audit all the existing pre-generated files and their directory structures for what filenames look like when we start to drop pieces of the path in the workflow names we generate.  I want to have something that is general and works - but also doesn't over complicate things improperly in some of the other things like 2_Studies or 3_Layers, etc... where I did not number or make sure things were named consistently.

On the AT30 audit depth, after seeing the per-shape examples (recorded in the art open topics' AT30):

> I'll want to revisit AT30 and go through a deeper audit just prior to working on it - it's fine for concept for now, but I don't understand how Showcase_Photo_ was removed or was that because of the directories - I need to see the full directory and current filenames in the audit to show how the rules impact them all and when things are removed - what rule kicked them out.  That will help me understand if I mis-stated a rule or just mis-understand a rule.  Either way, I'll want that - at least for enough samples in the entire series, including videos and other things that I forget to think about.  What it might mean is that we spend some more cycles on renaming art directories and art filenames and try to setup more warnings or output during the generator runs where the output filename looses too much - due to poorly named art .json files and directories.  Make sense?

After the SC13i GUI check (SC13i, SC13m):

> I like the show advanced input.   I had to switch the layout since the previous custom one had hard-coded values (which we need to ensure are re-set during the upgrade of any) and it did generate into sovereign-test/Sisters/Draknira/_custom/Curated/0_Edit/0b_Background/Basic/qwen ... which I think is fine.  So it picked up the group, category, character and got the stage, variant and engine right as well.  I also ran it back to back and it genreated two images.  I did first run it with the custom, so that's now I noticed things in what is in Custom are not right and the hard-coded values are wrong.  But that looks good.  Nice work.
> As a side - we should correct the st_file_naming_poc and the ST POC Filename Prefix labels in the custom node and in fact we should make any of our custom nodes of decent names.  They can be ST xxxxx as the names - even the Resolved filename values ... basically getting things done properly is important as we have moved beyond POC and into building things for real.    I have closed the stale tabs and at the genreal unsaved workflow in the browser and comfyui client.

The user's form answers: prefix node `STFilenamePrefix / ST Filename Prefix`, load node `STLoadImage / ST Load Image`, preview title `ST Resolved Filename`, package `sovereign_territories_nodes`, old types `alias`, rename the source folders now: yes, and:

> today a few custom node has some floating tool-tip with some text as well as the name in the title - what's the floating one for?

On the rollout (SC13j, SC13k, SC13m), December 31, answering: keep or replace `ST0_Qwen_Text`, accept the Sovereign Test renames and paths, approve the other installs, when to remove the old-name aliases:

> 1\.  Replace it - I was just looking at it and realized there's not a V2 of that - so that's why Beacon captured the question about retiring non-V2 workflows.  2. I accept.   3.  Approve the installs for all.  4.  We can remove them as we deploy the new ST nodes, single pass for all workspaces to get them correct - we'll just fix and move forward and I don't want legacy paths.  I am going to wipe the Sovereign Test outputs clean so we can start fresh testing again.  I'll put them into the comfy desktop archive just in case we need for now.

## SC14 source (verbatim)

The user, in chat on December 30, 2026, while SC13 was starting:

> There are also some docs/art files that probably need re-assessment and some need to be _archived as they are no longer valid documents related to work that was completed and we don't need them as active documents.  We have more docs/design on how certain this will work as well.  So need to ensure we re-align any existing docs to our latest plans and what decisions were made in the work on the last branch and how we're adapting.  If there are things in docs/art that are still important ot call out caps in the docs/design or docs/plans we'd also want to reconcile that.  We can do that when we get time - just wanted you to be aware of that as well since some of that ties to how we're now working in ComfyUI with the sidebars and custom nodes.

## SC15 source (verbatim)

The user, in chat on December 31, 2026, after the SC13 rollout:

> While we wait - I had a good back and forth with beacon about concepts of how the ST nodes and panels will be added/updated to support the dynamic poses, backgrounds and such - it'll definitely need your feedback since you're the one who will build it and we'll have to figure out the split of work between you focused on the GUI side and Beacon focused on the data/generator side.
> Basically, we'll support swappable items even for older hand-crafted templates - similar to how prompt-rewriting happens with ideo and nova where we'll have a workflow that has toggle to enable swappable prompt and send to a node that offers the slot selections and it would output a new prompt that feeds into the current Image Edit prompts like we have today.  Obviously we'll need to figure out how that works so that the prompt being fed into the subgraph becomes a non-editable field so the only thing you can edit is the prompt in the ST Prompt node (one of our new nodes.)
> We'll support both positive and negative prompts and feed in the negative when it can be used by the main engine.  I think it's a very, very cool approach - but I still am not sure how it all wires together with the panels also offering up the slot selections for ST Queue (which will include batch as well and also the swappable items based on the workflows chosen and what things).  So there's till some things will run into when we build a POC - but what I want to know are what are the other priorities we have ahead of getting to this point so we can work on all of that and get those out of the way and onto the V3 template POC work.
> Beacon has a lot to do to generate the "catalogs" of items for each slot for each workflow (since it's going to filter out the selections based on the underlying _set, _base set and such - and that's where a custom or curated one will likely just have access to the entire catalog since it wasn't tied to any underlying _set)   ... so lots of edge cases we'll encounter I have not thought about.   When you do pull Beacon's updates you'll see his design and notes.

Then (December 31, chat, after Harbor answered Beacon's phase review):

> I also want to ask if you agree with the approach to the nodes and whether or not we need more or less nodes and how it all comes together.  It was my initial concept about how a flow "could" work and honestly I don't know if it's the best or if we'd fold things into the ST Queue Folder node or how that one also fits into the entire flow or maybe it's still a stand-alone node that drive the queue of folders based on the selections in the workflow that's open.  Just need your thoughts enough to make the approach to the new pose prompting work in phase 1a tie to our entire set of nodes and panels properly based on your understanding - since you are the owner of that design we need to ensure is updated with the scope for phase 1a poses.

Harbor proposed one ST Prompt node with the swap built in, retiring ST
Folder Queue after SC11, run-time engine rendering, a set stamp with a
linked variant, and a choice of phase for the pose proof. The user
answered (question form, verbatim):

- One or two nodes:

  > The reason I felt for two nodes is that one node is just focused on the prompt texts and the other node was taking that as input and allowing the swaps to occur - and since that node will grow as we provide all the slots - I felt having two nodes might make the GUI less complex - but we'll also need to use the show advanced options in that node and keep the primary slots I swap visible and hide many optional ones I choose later one.  So that was my thinking ahead of time and we can always turn things into a sub-graph to make the final template simpler and hide some of these other - like we have done with all the nodes coming from the original/downloaded templates.

- ST Folder Queue:

  > I'm actually torn on this as it's a useful item to quickly have available in a workflow and yes it duplicates the panel, but sometimes it's easier to have it in a template for easy "running".  That said - if it were more like the floating "Run" and always available - it would be be useful in that manner.  So, if I answer freeze it for now and how things should work is that when we add these new nodes we are now working on the V3 of a template and we'd exclude it from V3, so it's frozen in V2 - which by our last rule we'd still support until we retire V2, so we'd first start with the ST2_xxx_Edit_V3 and follow our process - which we may find holes in as we do the work, since this is first time we'll be working on V3.  It may raise questions about how far back the ST Upgrade and other pieces support original templates, so that's decisions we'll need to make as we go.  What do you think?

- Engine rewrites at run time: "Yes: run-time render(swap(text), engine)
  in the node; compose only rewires". Set stamp and linked variant: yes.
  Where the pose swap is proven: "Prove pose swapping end to end in 1a
  (pull SC11, ST Prompt, picker, Upgrade into 1a)".
- Notes:

  > Please re-review the use of the ST Queue Folder and the concepts I answered.  I said to freeze it - however I am second guessing that as I do use it when I have a workflow selected and it's simple.  If it primarily shares the underlying code as the panel - then I'd like to figure out how to keep it as a quick access to run the open workflow without having to open the panel and change things.  Main reason is when I switch panels and switch back, it always resets the panel.
  > So if I am looking at a workflow and have it expanded, switch to the panel to run and then want to run another workflow, I have to click and re-expand to where I was and then run.  If the node is on the workflow, I just select a workflow - queue the the run, select another workflow, queue the run with the selections in the new ST Prompt nodes for each.  Where each may be saved with different slot selections by default.  If that makes sense - the panels operate more globally across multiple workflows which has a use case, but running the queue directly from each workflow is also easy for me.

Then (December 31, chat):

> Which my last comment brings up a question - I assume that we'll be able to handle the fact that in a workflow with the new prompt nodes that they can have preset selections and I can override them in a workflow and it will save them locally in the workspace - so if I do run that workflow for any engine, those settings pass throug - not just the prompts and images injected.  So our dynamic creation of Ideogram or Nova would also carry through the slot selections.

Then (December 31, chat, after Harbor's answer):

> So with that answer, I think I do want to keep the ST Queue Folder and it's possible we want to have other nodes like that as we advance on V3 so that I can pre-set toggles in the workflow and the panels can have option to "use workflow setting" for any slot so it queue's up using what I do have pre-selected in those workflows - whether it's preselected by the genreator or I did it by hand locally for testing.

Then (December 31, chat):

> and the panel also need the same toggle to indicate in a batch whether or not we'll choose to re-write the prompt or just take the prompt "as-is" for the queue ... that toggle would also control the contents in the panel and only show the selections if I choose the toggle to re-write the prompt or "configure slots" or whatever text makes the most sense.
> We'll need to settle on that terminology to make sure I figure out what to call it - I don't like rewrite the prompt as that's too technical.  We need something more aligns to the purpose of choosing the slots and also slots is too technical.  So what do we "call that" when I am choosing to pick a pose, change a background or any combination of things I am doing?

Harbor offered names (question form). The user answered, verbatim:

- Name of the switch:

  > What about Adaptations - so with Adaptations: On as a "toggle switch" if we can do that on the panel.  Then each other one is a drop-down (or possible a multi-select) if we choose to do that - so I could actually queue up 3 poses in a batch for example.
  > The other option is that if a panel can somehow have a way to put the multi-selections into a pop-up it could offer a larger space to choose them and then closing the pop-up window would show the selected ones in the panel.  Today with the approach, it's actually hard to see what I have selected in the multi-select boxes until I hit "preview" - which works right now, but as the number of slots is expanded the selection will become complex.  That's not an immediate need - but something to add to th eplan.

- Name for pose, background and so on:

  > We might want each logical section of slots to have their own title and grouping and each one labeled for the group - if that's what you're referring to here.

- Off-state label:

  > Use current  prompt - feels like it's consistent with Use open workflow.  Basically, we'll need to sort out the proper way to have items specified like we do in Input Images (all categories) - so when I pick poses a choice could be (all poses) or (all backgrounds) or whatever.  If that makes sense.  I know I'm answering multiple questions in my head.

Then (December 31, chat, after Harbor proposed "option" and "choice"):

> I like ST Adaptations for the node that is selecting those.  We'll rely on Beacon to help define the groupings - so for now we can just use Options for now and we'll change as we define the entire group of slots and what we call them.  As we go - we'll also want to always check on how things are working and improvements to the GUI - if we find we can use pop-ups for things instead of all inline on the panel that might be useful - like with how the Load Image node brings up an image selection pop-up.  Again, I don't know what a good GUI experience is like until I use it and then want to know just how advanced the panels and GUI can get to.  If that makes sense in either a node or panel where we are choosing the adaptations.

Harbor's resulting design (two nodes, the folder queue kept as the
per-workflow quick run on the shared job builder, panel state kept across
sidebar switches, the Phase 1a pose slice) is in
[prompt slots in the nodes and panels](../design/st-comfyui-panels.md#prompt-slots-in-the-nodes-and-panels-phase-1a-poses).

Then (December 31, chat, while Harbor built the nodes):

> Since you're working together - just keep committing and pushing in small chunks to stay in sync - always communicate, ask questions back and forth and keep on rocking and rolling.

and:

> Also, I told him about making sure we build code in smaller modules than in monolithic pieces - and if you see mis-matches, don't shim them together just to make them work - discuss a refactor approach with Beacon so the code is clean as it can be as we build these new pieces.

and:

> You can re-iterate that to him in a commit as well.

## SC16 source (verbatim)

The user, in chat on December 31, 2026, after the SC15 priorities answer:

> I agree we deal with text-only V2 workflow and get one created and it should be aligned and I think we have some art to deal with.  We also need to make sure the Video workflows are updated as well - I think we did that, but I also tend to forget about video items, so just asking.  After this - I want more details about which items are next, not just the id's but what each is so we can tackle them in order.

Video check (Harbor, December 31, read-only): the repo's
`ST6_MiniMax_Match_V2` and `ST6_MiniMax_Reel_V2` and all 1,157 deployed
video workflows in the nine V2 installs use ST Load Image and ST
Filename Prefix (the unsuffixed ST6 masters in `_templates` aside, by
design). The check found the SC13-D20 hero-folder bug.

Rollout (Harbor, December 31): `comfy-nodes --apply` installed the SC13-D20
fix and the no-input naming in all 11 V2 installs (3 files each). `deploy
--all -w "Sovereign Territories"` added `ST0_Qwen_Text_V2` and converted the
15 brand text workflows to V2 (3 video workflows updated). The read-only
prefix audit for that install reports 0 failures and 0 output collisions;
Angel Primes and Drakn Bound re-audits report no hero-folder leaks. ST
Upgrade still refuses text workflows; `v2_workflows.py inplace` converts
hand-made ones. Rebuilding them on the text template in ST Upgrade awaits
the user. Next: restart ComfyUI, then a no-render GUI check of one brand
text workflow.

The user's answers on December 31, 2026, in the question form (Harbor's
options: the repo archive or `_templates/_archive` in each install; ST
Upgrade leaving text workflows alone, rebuilding them, or converting in
place). Archive: the repo archive. ST Upgrade:

> If I hand-curate a text based one in an older template, I would also want the ST Upgrade to handle it.  So that in either case it can be converted based on the genreator or in the GUI.

Notes, same form:

> I'm also not clear on whether this was a one-time conversion of a _custom, _dynamic workflow or whether or not if I do find an older one I had saved outside of my workspaces - whether or not the conversion would handling setting the proper prefix values for that - if I had one that was an early V2 version.

Harbor's answer: deploy converts generated workflows on every deploy but
never touches hand-made `_` folders; those were converted once by the
SC13k `v2_workflows.py inplace` run, and ST Upgrade converts one at any
time. An early-POC V2 file could not be converted at all (SC16a). The
user approved SC16a and SC16b and added:

> What if I have an original or even older curated one that was non-V2 will that get upgraded still in the ST Upgrade?  Basically just making sure we can handle both original and variations of V2 since it's been evolving from POC to a production V2.

Then, while SC16a was being built (recorded as a standing rule in the
[template versions design](../design/workflow-template-versions.md#upgrading-older-workflows-always-supported)):

> I am fine with some of the one-time conversions, but just always need to be clear on when we're doing that vs. making sure our upgrade and generation systems are always aware of the multiple verions we support and if I pulled something up that I do find is old and curate one, I can always ST Upgrade it in place.  That needs to be a rule we support.  Even if it just keeps the prompt, image and specific values we do bring forward and other things re-arrange or re-set.

After SC16a and SC16b were installed, the user answered Harbor's
question form (December 31): GUI check "Yes - ComfyUI is restarted now,
go ahead"; SC16c "Add it now (preview default, --apply, backups,
help/menu)"; the reply to Beacon (pose-first superseded, SC11 first in
1c, contract drafting split) "Yes, reply as proposed"; and the note:

> He's pulled you other updates and waiting for your replies to all his questions he has for you in the collab about Phase 1
>
> Phase 1a that is

Harbor answered Q-3747a11e71cd-5 to -7 in the
[phase review reply](../collab/2026-12-22-harbor-beacon-sync/messages/20261231T200000Z-agent-095bbee8af3a-phase-review-reply.md).

After both contracts were agreed (Beacon's five points accepted by
Harbor), the user confirmed the Phase 1a start in Harbor's question
form ("Start Phase 1a now": yes), with:

> Yes, but Beacon has one last update for you about what we decided about Pose and how it will work and what he's going to build.

and, for pose companions:

> You'll see what Beacon decided when you pull.

Beacon's
[pose unit message](../collab/2026-12-22-harbor-beacon-sync/messages/20261231T204000Z-agent-3747a11e71cd-pose-unit-start.md)
records that decision: a pose replaces the `Stance:` (renamed from
`Body:`), `Head:` and `Pose:` lines; `Gaze:` and `Expression:` stay in
1a. Harbor starts SC11.

While Harbor built SC11 the user stepped away (December 31):

> Go ahead and build as much as you can without me - I'll be back to check later and you can commit and push back and forth with Beacon - checking every hour for updates or stopping when you two are both blocked.  As eachother for help if I am not available.

and:

> There's also probably apis to comfy if you need to stop and start the server while I am gone - so you don't even need me for that.

After SC11 was pushed, on documentation (December 31):

> As you are doing the work - any docs/analysis, docs/art, docs/plans, docs/design also need to be kept in sync with the work, findings, changes to design etc....

Each Phase 1a slice therefore updates its owning design, analysis, art
and plan documents in the same commit as the code.

## SC17 template versions

Added December 31 from the user's direction (source below). The pattern
is in the [template versions design](../design/workflow-template-versions.md);
this section holds the work. **Gate:** SC17a starts with the V3 work
(SC15 and Beacon's PV7); nothing here changes the current V1-to-V2
deploy before then.

- [ ] **P1 ai** SC17a Make V2 the source. The generator clones the `_V2`
  templates directly and deploy stops converting generated V1 workflows
  (the `convert` path stays for hand-made and downloaded ones); then V1
  (the unsuffixed masters) is archived with its deploy copies removed
  after a backup, and `v2_workflows.py templates` stops building V2 from
  V1. Includes the text master (`ST0_Qwen_Text`, SC16). Archived
  templates go to the repo's `workflows/_archive/templates/` (TV-Q1,
  decided by the user December 31), so installs list only the active
  pair.
- [ ] **P1 ai+you** SC17b Record the active pair once (design TV-Q3):
  baseline and candidate per template stage, read by the generator,
  deploy and the ST tabs, with a test that at most two versions are
  active and that each active version's templates exist.
  Progress (Harbor, December 31): the `versions` block is in
  `workspaces.json` and its schema (the engine-level `standard` flag is
  gone), `source_naming.engine_registry` checks it and publishes
  `baseline`, `active` and `standardByVersion` in `engines.js`, and
  `engine_dirs(engine, version)` answers per version, with tests. The
  prefix audit compare on Sovereign Test shows 0 changed V2 output paths;
  installed there. Open: the test that each active version's templates
  exist waits for the first V3 template (TV-Q4).
- [ ] **P1 ai+you** SC17c Generation by version: baseline by default, a
  workspace or stage may ask for the candidate or for both side by side
  (Sovereign Test `0_Edit` first), with distinct workflow files and
  output folders (TV-Q2).
- [ ] **P1 ai** SC17d The ST tabs: a version choice beside the engine in
  ST Queue and ST Upgrade, defaulting to the baseline and listing the
  candidate only when installed.
- [ ] **P2 ai** SC17e A promote-and-archive launcher with a preview and a
  read-only check: promote the candidate, archive the version before the
  baseline, regenerate and redeploy with a parity report. Documented in
  the workflows README and `bin\help.cmd`.
- [ ] **P1 ai+you** SC17f Qwen21 is V3's default engine (user, December
  31; [design](../design/workflow-template-versions.md#v3-default-engine-qwen21)).
  V3 workflows are generated on Qwen21 in the stage's main folder, and Qwen
  becomes an ordinary engine like FireRed (an engine subfolder,
  pre-generated or composed at queue time), so V3 needs no
  `ST2_Qwen_Edit_V3`: the Phase 1a candidate is `ST2_Qwen21_Edit_V3`
  (to confirm with Beacon). This covers the generator's default engine
  and its "pregenerate must include qwen" check; the `qwenTemplates` and
  "Qwen source" of composed engine copies (the stamp, `compose.js`,
  `engine_render.render`'s workflow name); and ST Upgrade, which keeps a
  hand-made workflow's own model. V2 stays on Qwen until it retires.
  Output paths keep their engine folder (`{engine}` is in every preset), so
  only workflow file locations move; a parity report lists every move.
  The standard (main-folder) engine becomes a per-version setting, since
  V2 and V3 sit side by side; every place that assumes Qwen (generator
  check, `compose.js`, ST Queue, ST Jobs, ST Upgrade, the published
  choices, the stamp, `batch_queue.py`, `jobs.py`, tests) is listed in the
  [design table](../design/workflow-template-versions.md#v3-default-engine-qwen21)
  and each gets a test. Depends on SC17b (the active-pair record).
  This is the tools side of Beacon's
  [PV5](2026-12-22-art-workflow-v2-prompts-prototype.md) (Qwen21 as the
  standard engine). The engine registry (the "catalog of engines",
  `workspaces.json` `engines`) records which engine is standard for each
  version, and everything is driven from it: the generator, `engines.js`,
  `st-engine-choices.json` and the ST tabs. Split and registry shape are
  agreed with Beacon in the
  [sync thread](../collab/2026-12-22-harbor-beacon-sync/README.md)
  (2026-12-31). Beacon (PV5) changes the generator's hard-coded `"qwen"`;
  Harbor (SC17f) changes the readers. The shape is one top-level
  `versions` block in `workspaces.json` (`baseline`, `active`, and each
  version's `standard` engine). `engine_dirs(engine, version)` gives
  folders per version, and the published registry adds
  `standardByVersion`. Qwen is composed only in V3 unless `engineChoices`
  pre-generates it, and the `Stance:` rename joins regeneration wave 2.
  Workflow names are considered together with the switch (user, December
  31): the open-topics plan's
  [AT30](2026-12-10-art-open-topics.md) short names (no hero or engine
  word, the path and model supplying them) would let V3's main-folder
  workflow carry no engine word at all, so a later change of default
  engine renames nothing. Lean: V3 generated workflows take AT30 short
  names while V2 keeps today's names, after AT30's deeper audit and the
  user's approval; `compose.js`'s `_Qwen_` name rewrite and the prefix
  audit must then handle names without an engine word.
  Progress (Harbor, December 31): the registry side is done (SC17b
  progress) and the generator's `engineChoices` check reads the standard
  engine from it rather than a literal; the per-version readers in the
  design table remain. The rule for a workflow's version is agreed with
  Beacon (Q-095bbee8af3a-15) and built (December 31): the template's
  `extra.st_version` stamp, else V3 when the graph holds ST Prompt, else
  the baseline, in `workflow_stamps.py` and `web/workflow_stamps.js`
  (`workflow_version`, `standard_engine`; one shared fixture;
  [design](../design/st-comfyui-panels.md#workflow-stamps)). Next: switch
  each reader in the design table to `standard_engine`.

### SC17 source (verbatim)

The user, in chat on December 31, 2026, while SC16 was being built:

> What I also recommend is that we'll _templates/_archive the original versions (without V2) as we add the V3 versions that will support the nodes - so in theory there are only 2 "active/working" templates we support in any release and that generation CAN use either/or for pre-generating either V2 or V3 (for example) or both ... so I can test side-by-side in certain cases.  Same with the GUI, when we select "engine" we can also select "version".
> So as we roll out and start testing V3, we still have V2 as the default and only use V3 for the things we're ready to test with.  Those details will come as we go - so that we don't explode the number of pre-generated workflows with having BOTH versions pre-generated - which I will likely ask for in 0_Edit as we start ... the testing of V3 work and all the new nodes we'll be adding.
> Basically, keeping a baseline of V2 active while V3 is being tested in Sovereign Test - but all others remain on V2 if we do any deployed UNTIL we start to upgrade them all.  We definitely need a standard for this as we'll build V4 at some point and want to _archive V2 and still support V3 while V4 is being worked on.
> Hope this makes sense in how I think about just how many "active" templates we support at a time.  So this can be written up as a docs/design or some other docs/art - depending on where it should reside.  I mean the pattern for how we support templates - and we also need tasks to handle this during the upcoming work.

The user, December 31, while Harbor built the Phase 1a nodes (SC17f):

> I'm also of a mind that V3 default should be Qwen21 as the one we're using - so, that's also something we need to do as we build V3 versions - Qwen is still available, but would then exist in the Qwen subdirectory - it's a shift, but that was also supposed to be part of V3 work.

and:

> That would change the generator in which one is in the main directory and that qwen if generated now would be like firered and others.

and:

> Probably has other implications in the ST panels for what is default and such ... so we'll need to ensure all items are covered.  Sorry for confusion.

and:

> It also brings up the catalog of engines - which is in the plans as well to be able to specify in the catalog of engines which is default and drive from that.

and:

> You'll have to communicate and coordinate this with beacon - pushing and pulling while I'm not here.

and:

> As we do this, we'll also have to consider the short names of workflows as we switch the default engine - also already in the plans.

and:

> There's many things going in parallel - mainly to control the regeneration effects and re-naming of things, but use your judgement on when to apply the various pieces together - and talk to Beacon as well.

**Bundling (Harbor's judgement, December 31; proposed to Beacon as
Q-095bbee8af3a-10).** Work that changes no generated file lands as it is
built. Everything that renames or regenerates goes out together, once
per stage, with one parity report:

1. **No regeneration (now).** The ST Prompt and ST Adaptations nodes, tested
   on a hand-built Qwen21 workflow. The SC17f readers made
   version-aware with V2 unchanged: the prefix audit `--compare` shows
   zero differences. Beacon's inline-pose move into motion files, proven
   by unchanged generated prompts.
2. **One V3 wave in Sovereign Test `0_Edit`.** `ST2_Qwen21_Edit_V3`, Qwen21
   in the main folder with Qwen as an engine copy, AT30 short names if the
   user approves them after the deeper audit, and the `Stance:` rename.
   This is one regeneration and one deploy, with `bin\audit.cmd prefix
   --compare` before and after and one rename-only commit to limit
   history loss. V2 everywhere else is untouched. The user renders and
   archives old outputs by hand.
3. **Later waves** extend V3 stage by stage under SC17c, each with the same
   report. No wave mixes in an unrelated rename.

User, January 1, 2027, on the V3 template:

> Did we create a _V3 template and publish to _templates?  I don't see it there ... so want to make sure we're not updating the V2 template with the items and we have a new ST2_xxx_Edit_V3 we're working on and using that.

and:

> I adjusted some locations of nodes in the V3 template - please pull it back and regen the V3 workflows

**V3 template layout pulled (January 1, 2027, Harbor).**
`pull --only templates --force` brought `ST2_Qwen21_Edit_V3` back from
Sovereign Test. No other template differed. The template is built from
its V2 twin (`v2_workflows.py templates`), and that build keeps a hand
layout (`keep_layout`). So the file was rebuilt, which kept the eight
moved nodes, and `make --version V3 --create --apply` then gave 40
re-laid-out workflows. Both were deployed to Sovereign Test.

The rebuild did not keep three other parts of the save:

- the subgraph's input order, with the ten images first;
- ST Adaptations' test pick `crouch-ready`, now `Use current` again;
- ComfyUI's resave additions (`format.channels`, `widgets_values_named`).

The saved file is kept as the ignored
`tmp\ST2_Qwen21_Edit_V3.user-save-20270101.json`. Open, held for the
user: should a template's subgraph input order count as layout? If it
should, `keep_layout`, ST Upgrade and make must carry it, and the change
needs Beacon's parity.

User, January 1, 2027, on testing:

> Go ahead and use the cli and api's to queue up a bunch of workflows or navigate with playwrite in the gui to do them, check the images actually change poses and verify it end-to-end

**Pose end-to-end renders (January 1, 2027, Harbor).** The user allowed
these test renders. `batch_queue.py` has no pose choice, so the jobs were
queued from the browser. Each loaded `_v3`
`Female/0_Edit/pose/Pose.json` into an ST Queue tab with its path stamp,
picked a pose in ST Adaptations and queued it. All used one input photo,
of a woman seated in a car. Every queued prompt carried the pick and the
linked negative. Seven jobs also carried `st_source`, and each saved to
its own variant folder
(`.../Female/0_Edit/pose/<pick>/qwen21/`), except the off run, which
saved with no variant folder. Those seven are off, the first crouch (`27670bf8`) and
the five other picks. The six crouch repeats (`685f063f`, `e199b21c`,
`0b6f0db8`, `6bfa41b4`, `307d57d1`, `8d28df0a`) were queued from
duplicate `ST Queue (n)` tabs. They lost `st_source` to the stamp bug
below and saved to `Models/victorya_vale/` as three files. The first
four repeats kept the original seed, so ComfyUI reused one image
(`_00001`). Seeds 424242 and 987654321 gave `_00002` and `_00003`.

| Pick | Prompt | Result |
| --- | --- | --- |
| Off | `74212228` | Default relaxed three-quarter, studio |
| `profile-left` | `f3f5d6b2` | Correct |
| `back` | `e05a0f66` | Correct |
| `standing-hip-hair-touch` | `24e04e13` | Correct |
| `relaxed-front` | `53efe009` | Correct |
| `three-quarter-left` | `e5844318` | Correct |
| `crouched-forward-camera` | `27670bf8`; repeats `307d57d1` (seed 424242), `8d28df0a` (seed 987654321) | Unchanged, still seated |

The crouch swap itself is correct, reproduced offline from the queued
prompt. Three seeds kept the seated photo. Its wording is with Beacon
([message](../collab/2026-12-22-harbor-beacon-sync/messages/20270101T180000Z-agent-095bbee8af3a-pose-e2e-renders.md)).

The run also found a stamp bug, fixed and installed. A duplicate tab that
ComfyUI named `ST Queue (3)` counted as an unsaved workflow, so its jobs
lost `st_source` and saved to `Models/victorya_vale/` with no group,
stage or variant. `isScratchTab` (`web/stamp.js`, tested in
`stamp.test.mjs`) now treats `<ST tab> (n)` as the same tab. Two renders
queued from `ST Queue (8)` and `(9)` kept the stamp. Stray test outputs
under `Models/victorya_vale/` in Sovereign Test's output folder are the
user's to archive.

User, January 1, 2027, after the renders:

> Why were there so many queues?  Is everything fixed or what needs to happen?

Then:

> You can also make fixes to simple things and just tell Beacon you did it ... but I did ask him to check your comments, but both of you can work on things end-to-end as necessary, but your focus is on the gui work - but you do share things as well.

Then:

> Keep on innovating as you go and check how the GUI looks and also make changes to improve things as well.  I like using the toggle switches that are present in Ideo and Nova for turning things on and off - so make sure to check other existing templates for how they did the GUI and how you did.

**Switches for on/off (January 1, 2027, Harbor).** The stock Ideogram and
SenseNova templates use `PrimitiveBoolean` nodes, and the Ideogram one is
promoted to the subgraph's face (`magic_prompt_rewrite`). The frontend
draws them as switches. ST Adaptations' `adaptations` input had
`label_on`/`label_off`, which made the frontend draw two buttons instead,
with "Use current prompt" cut off. Changes:

- The node input has no on/off labels, so it draws a switch; the tooltip
  keeps "Off (Use current prompt)". Name, type, default and saved
  `widgets_values` are unchanged, so no workflow needs regenerating.
- `st_ui.toggleSwitch` draws panel on/off settings as switches: ST Queue's
  Adaptations and Follow finished jobs, and ST Upgrade's Include
  subfolders, Its own engine and Replace copies. Engine lists stay
  checkboxes.
- ST Upgrade's "Also make copies for" heading was a label around every
  engine box, so clicking it ticked Qwen; it is now plain text.

The rule is [principle 7](../design/st-comfyui-panels.md#principles).
Installed in Sovereign Test and checked in the browser (both tabs'
switches draw and change state). The node switch was checked without a
restart: the browser was served the running server's definitions without
the two labels, and ST Live's ST Adaptations node drew a switch, in the
same style as the Qwen node's `custom_size`, with the pose choice below
it. The server itself still sends the labels until its next restart.

### Node sizes and layout

User, January 1, 2027:

> Can we also make the negative prompt text fields smaller in the template as well.  You can look at the spacing of things in the GUI especially the V3 template and for main prompt it should be larger and negative text prompt smaller.  I like the enhancements so far and this is proving out the approach pretty well.  We'll eventually need to work on the multi-selection of poses in a single queue as well - so we can pick a top level of directories and potentially queue up subdirectories and/or specific poses.  If that makes sense.
> Alway ensure the location of the nodes on the V3 template are well placed in some order that makes sense.  I did that initial placement in the template so ultimately that's what you need to do and to also look the side of all nodes and adjust if needed.  Even on the ST Filename we can move certain things to the advanced options that aren't used often.  It's all about what is and isn't necessary given how we have things connected or not.  But what we're doing is awesome so far.  I might also eventually want a better image size selector that could also allow me to choose a size that's different from the incoming.  I believe some other templates do have that - maybe in _raw or other places.  We could have an ST Image Sizer that allows advanced options and a toggle to do that.

**Done (January 1, 2027, Harbor).** The rules are in the design under
[node sizes and layout](../design/st-comfyui-panels.md#node-sizes-and-layout).

- Text boxes: the frontend shares a node's spare height between its
  multiline boxes. A new `Sovereign.NodeFit` extension
  (`web/node_fit.js`, tested in `node_fit.test.mjs`) gives ST Prompt's
  prompt box at least 160 px and keeps the negative box between 56 and
  110 px. On any node, a box fed by a link shows no text, so it shrinks
  to its label (the Qwen subgraph's two prompt boxes); it gets its size
  back when unlinked.
- Advanced inputs: the node's minimum size now leaves out advanced inputs
  while they are folded behind "Show advanced inputs". Before, loading a
  workflow stretched ST Adaptations from 180 to 244 px and the prefix
  from 460 to 544 px, into the node below.
- ST Filename Prefix: `fallback_name` and `fallback_id` moved behind
  "Show advanced inputs", with tooltips. The required inputs keep their
  order, so saved `widgets_values` are unchanged. Layout, custom
  pattern and group stay visible; `variant` shows as its link.
- The V3 template is laid out in five columns, left to right in the order
  the data flows: input (Load Image, Folder Queue), prompt (ST Prompt,
  ST Adaptations, Get Image Size), engine and naming (Qwen, ST Filename
  Prefix), output (Save Image, Resolved Filename) and compare (Image
  Compare, the collapsed Compare source). The two notes sit to the left.
  Each node is sized to what it shows.
- Regenerated the 40 V3 workflows (positions and sizes only; a second
  run left all 40 unchanged) and deployed them and the template to
  Sovereign Test. Checked in the browser: the template loads at the saved
  sizes with no overlaps (`tmp\v3-layout-final.png`, not kept).
  Tests: node suite 72, `test_v3_upgrade` and V3 deploy 10, JS tests
  passed.
- The Python change (advanced fallbacks) and the ST Adaptations switch
  reach the node after the next Sovereign Test restart; the JavaScript is
  live after a browser reload.
- Later tasks from this message:
  [SC19](#tasks) (several poses in one queue) and [SC20](#tasks) (ST
  Image Sizer).

**Crouch catalogue and swap cache (January 1, 2027, Harbor).** Beacon
grounded the crouch pose in the shared view and regenerated the
catalogue
([message](../collab/2026-12-22-harbor-beacon-sync/messages/20270101T192000Z-agent-3747a11e71cd-crouch-grounded.md)).
`comfy-nodes --apply` published it to Sovereign Test. ST Adaptations had
no cache key for the published files, so ComfyUI could reuse an old swap
for an unchanged pick after a republish. Its `IS_CHANGED` now returns the
size and modification time of the choices and engine-rule files
(`published_key`, tested in `test_naming.py`; node suite 73 passed).
Installed; live after the next restart. Then Harbor re-renders only
`crouched-forward-camera` at seed 1070478148268574 with the car photo
([reply](../collab/2026-12-22-harbor-beacon-sync/messages/20270101T200342Z-agent-095bbee8af3a-crouch-catalogue-installed.md)).

**0_Edit pose matrix (January 1, 2027, Harbor).** The user wrote:

> You can test again, restarted - then move onto next items as you see fit, assuming it's all working as we expect.

Then:

> We should try all the various 0_Edit variations to see how it works as well - basically going through each 0_Edit to see if the pose takes hold in them all ... might be quite a few - but it'll be useful.  And we should test with other images where a person is already standing and maybe just a head shot to see what happens with the poses in all of 0_Edit series.

- The crouch re-render (Run route, seed 1070478148268574, car photo)
  crouches, so the grounded catalogue and the swap cache key work.
- Matrix queued from the real ST Queue panel: the 40 V3 `Female/0_Edit`
  workflows (background 8, cleanup 7, deluxe 9, enhance 7, full 7,
  pose 2) × 3 images, one per character folder at cap 1: a head shot
  (catalina_moreno), a standing three-quarter photo (lora_cross) and the
  seated car photo (victorya_vale). Adaptations on, pose
  `crouched-forward-camera`; 120 jobs, all stamped.
- The Folders source on `Female/0_Edit` also found the 45 older V2
  `qwen21` copies, which have no ST Adaptations and would have run as
  saved. ST Queue now has an **Only workflows with ST Adaptations**
  switch (default on) that leaves them out and lists them in Preview
  ([design](../design/st-comfyui-panels.md)); tested in
  `adaptation_jobs.test.mjs`. Installed; live after a browser reload.
- ST Jobs showed the variant as a raw link (`['485', 1]`) because the V3
  prefix's `variant` is linked from ST Adaptations. `jobs.describe` now
  reads a linked ST Adaptations as its pick (blank when off or "Use
  current"); tested in `test_batch_queue.py`. Live after the next
  restart.
- Results (120 of 120 succeeded; contact sheets viewed, not kept):
  the crouch took in all 40 workflows on the head shot (the model
  invents the body) and on the standing photo, and in 38 of 40 on the
  car photo. `Deluxe_Custom` gave a cross-legged sit on a bed and
  `Pose_Custom` a half squat there; workflows that keep the car crouch
  on or just in front of the seat. `Deluxe_Custom` and `Pose_Custom`
  replace the scene on every image (their saved prompts). Reported to
  Beacon
  ([message](../collab/2026-12-22-harbor-beacon-sync/messages/20270101T224637Z-agent-095bbee8af3a-pose-matrix.md)).
- Routes checked live with the pose: the real Run button, ST Queue,
  the ST Folder Queue node (petra_cole, 1 image) and the scratch-tab
  Run; each job carried `st_source` and the pick.

### Adaptation groups and pop-ups

**January 1, 2027 (user, after the pose matrix).** The user asked:

> So, what is next to do?

Then:

> If we've proved poses - what is next?  Beacon needs more work!

Then:

> We'll want to start getting the new adaptations organized into groups on the new node or maybe a series of nodes focused on the adaptations - whatever will make the most sense in the GUI and ST panels.

Then:

> The ST Queue panel is getting quite complex and that's something to think about how it works with pop-ups instead of inline selections - that's a major focus for you and how you bring more things into the GUI

Harbor's proposal is in the
[panels design](../design/st-comfyui-panels.md#pop-up-pickers-and-adaptation-groups-january-1-2027):
pop-up pickers in ST Queue ([SC18](#tasks), now P1) and one ST
Adaptations node per group ([SC21](#tasks)). Beacon is asked for the
groups in the slot registry, alongside closing the pose slice (the
`Stance:` rename and the checker's data half) and the next slots'
catalogues
([message](../collab/2026-12-22-harbor-beacon-sync/messages/20270102T005141Z-agent-095bbee8af3a-adaptation-groups.md)).

**January 1, 2027 (user, answering Harbor's three questions).** The user
wrote:

> 1\.  I am fine with one node per group and we can create a sub-graph to pull them into a single "node" with all the pieces - I think that's how it can work.  that way each node has it's own focus, but a subgraph can bring them into a single node at the top.  Does that make sense.  2.  Not sure about this, I'll need to test and see.  3.  Yes, start and let's experiment and see what works.

Agreed: one node per group, optionally wrapped in a ComfyUI subgraph that
shows as one node at the top level. The panel shape is an experiment
for the user to try. Step 1 (shared pop-up modules and the Adaptations
pop-up in ST Queue) has started. The design notes what a subgraph means
for the readers
([design](../design/st-comfyui-panels.md#pop-up-pickers-and-adaptation-groups-january-1-2027)).

**January 2, 2027 (user, after trying step 1).** The user wrote:

> So - when I was thinking of pop-ups, I would think there would be one pop-up per grouping, or per selection - like poses is it's own pop-up, background, lighting, etc... so that in the pop-up you're selecting a specific thing.  Not all adaptations in a single one.
> So, that would also apply to things like the input images, workflows, tempaltes, etc... all of them would eventually get a pop-up for the choice for that one thing.  I like how it works, but it also needs to show them more in a line-item below the selection.  So each pose on it's own line as chosen.  Each image or folder chosen,  Each workflow.
> I hope that makes sense, but the work we did was pretty awesome.  So when it comes to the workflow itself, would you recommend one node with pop-ups for all or nodes for each or a combination of both where each node is a group of items and we can have a pop-up for each specific slot.  That way it's not a huge node with all slots but each group of slots is it's own node.
> And in the panel each group has a tile for the group and each slots is a "choose" button with a pop-up for each item.  Is that a decent UX or what is the best UX.  I love the fact we did prove several things here.  So now it's time to figure out what we think the first cut at the UX will be and we'll -as always- try it and adapt.  But great work to you and beacon.
> So adding in the next group or slot will help also figure things out.

Harbor recommended the combination: a node per group, a pop-up per
option, and in ST Queue a tile per group with a row, **Choose…** and line
items per option. That is the first cut, to try and adapt
([first cut](../design/st-comfyui-panels.md#pop-up-pickers-and-adaptation-groups-january-1-2027)).
The Adaptations part was rebuilt and checked live the same day. The user
also noted a large queue of 0_Edit pose renders was running, so Harbor
queued nothing and did not restart Sovereign Test.

**January 2, 2027 (user, same evening).** The user wrote:

> I was also thinking the pop-up would apply to the nodes as well as panels to keep selections consistent as we come up with the approach.  So for all complex selections a pop-up is probably more appealing than the multi-list selection - but I also need to continue to try things and see which UX is best - if you follow.

Recorded as a working rule in the design, still open to change as the
user tries it: complex selections in nodes and panels use the same shared
pop-up, not inline multi-select lists.

## SC22 and SC23 source (verbatim)

**January 2, 2027 (user, after the Lighting and Wearing merge).**

> One thing that I would like to see on the main area is the final prompt that's used.  Right now it's hidden and not shown in a text field even if I pull up a completed workflow.  Much like we show the resolved filename, we need to show the resolved prompt.

**January 2, 2027 (user, while SC22 was being built).**

> One additional thing - I need a way to cancel a queue that is in progress if I do queue up a large run and then change my mind prior to it queueing up all jobs - lower priority, but it's something to add at some point

## SC24 and SC25 source (verbatim)

**January 2, 2027 (user, after restarting for SC22).**

> I restarted it - but a few things - why is the lighting coming through as an override and not as a selection like Poses was.
> I think we need a consistent approach to how the queue panel and queue folder work for each adaptation and to make sure they are aligned and working same way - establish some standards if we choose different types.
> Lastly - I am also thinking that a free-form option for each one where I could type in my own text for a custom adaptation would be useful.
> I will be writing up some feedback as I think that the large number of poses in the pop-up could be arranged better and as it's a mix of poses, motions and such and I feel like having a pose-builder type option to create poses would also be useful in terms of choosing head, body, arm, motion, holding, etc... since our list of poses - is a hybrid of all sorts of things.
> If you can look at them and think about how a Pose could be made up of multiple things and/or grouped better or just different options to address the complexity of what exactly IS a pose and what is a motion, what is holding, etc... I think that might make things more adaptive than it is now - that may be a longer term objective, but as we move ahead - I want to understand and continue to evolve things as I try them.
> These are many different things, not a single thing to consider as the same will come through with outfits and wearing from top to bottom to footwear to jewelry etc... I want to make sure that while we have some art that bundles things into a single statement that maybe we need to refactor some of those or offer those as a "complex" type items vs the simple form of items.
> It's fine to have curated/complex items as well as simple and ones we combine into a complex pose as an example.
> Does this all make sense to think about?
