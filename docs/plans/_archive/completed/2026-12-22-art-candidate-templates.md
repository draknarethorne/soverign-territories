# 2026-12-22: candidate image-edit templates

**Status:** done (archived December 30 at the close of
`work/sandbox-rebase-acceptance`. NT1 to NT12 and the branch-close gates
BC1 to BC5 are closed; the remaining prompt, pose and template items moved
to PV1 to PV6 in the
[V2 prompts prototype plan](../../2026-12-22-art-workflow-v2-prompts-prototype.md)
and the sidebar and tool items to SC1 to SC11 in the
[ST ComfyUI tools plan](../../2026-12-30-st-comfyui-tools.md). See the
[Result](#result). This is a historical record; do not execute it as a
backlog.) **Former gate:** Beacon's V2 rollout to
every workspace and Harbor's acceptance of the
[December 22 regeneration handoff](../../../handoffs/_archive/completed/2026-12-22-harbor-workflow-regeneration/README.md).
Implementation runs on the shared next-phase branch, alongside the
[V2 prompts prototype](../../2026-12-22-art-workflow-v2-prompts-prototype.md).

**Stream:** the workflow stream. Harbor leads this plan (new models and
templates); Beacon leads the prompt prototype. The machine is Harbor's
(RTX 5080, 16 GB), which is faster than Beacon's.

**Evidence:** the dated
[template analysis](../../../art/template-analysis-findings.md) holds the
candidate list, model sizes, turbo options, licences and external
benchmarks. This plan orders the work; it does not restate that analysis.
The stage-template rules are in
[workflows/README.md](../../../../workflows/README.md#stage-templates).

## Result

Archived December 30 by the user's choice in the final branch review
(BC5). No open checkboxes remain. Dispositions:

- **Delivered:** the candidate masters and `_V2` twins, the sampled Female
  `0_Edit` candidate engines, the measured comparison (the
  [art engine trials](../../../analysis/art-engines/README.md)), ST Upgrade
  (NT10), the ST Batch, ST Jobs and ST Live tabs (NT11) and queue-time
  engine composition with the ST Queue tab (NT12), installed in every
  install and checked live by the user (BC2).
- **Moved:** prompt, pose and template items to PV1 to PV6 in the
  [V2 prompts prototype plan](../../2026-12-22-art-workflow-v2-prompts-prototype.md#transfers-from-the-candidate-templates-plan-december-30);
  sidebar and tool items to SC1 to SC11 in the
  [ST ComfyUI tools plan](../../2026-12-30-st-comfyui-tools.md).
  Transfers are not completion.
- **Design and evidence homes:** the
  [ST ComfyUI panels](../../../design/st-comfyui-panels.md),
  [ST Chain](../../../design/st-chain.md) and
  [art prompts and engines](../../../design/art-prompt-engines.md)
  designs, and the dated
  [template analysis](../../../art/template-analysis-findings.md).

## Outcome

The user can compare each candidate model against the current Qwen 2511 and
FireRed edits, on the same generated prompts and inputs, and then adopt,
keep testing or archive it. Each candidate has:

- an STx master and its `_V2` twin in `workflows/_templates`, built in the
  style of the current masters;
- a sample of generated Female `0_Edit` workflows, including `_Custom`
  versions, that deploy only to Sovereign Test;
- measured speed, peak VRAM and identity score beside the user's visual
  judgement.

Nothing here changes the supported set until the user adopts a candidate.

## Decisions (December 22, user)

| Topic | Decision |
| --- | --- |
| Plan home | This holding plan, separate from the prompt prototype |
| Candidates, in order | Ideogram 4.6, Qwen Image 2.1, Qwen Image 2.1 Turbo, SenseNova U1.6 (turbo switch), Qwen 2511 with the action LoRA. The others are optional (below). Limit downloads, but do not skip a high-potential model. |
| Template deployment | The new STx and `_V2` templates may deploy to every workspace's `_templates`; they are few files |
| Generated test workflows | Only in Sovereign Test, for the Female `0_Edit` series. A small code change is acceptable, a large one is not, to avoid collisions with the V2 and prompt work |
| Sampling | A candidate engine in the generator, so the sampled workflows carry generated prompts and refresh with the data |
| Sample size | Two or three per `0_Edit` group plus the `_Custom` versions, about 20–25 per candidate |
| Ideogram licence | Acceptable for testing; revisit only if Ideogram is adopted for commercial use |

### Optional candidates

| Candidate | Why it might be added | Harbor's view |
| --- | --- | --- |
| Mage-Flow Edit Turbo | 4B model, 4 steps: the fastest candidate. An STx wrapper (`ST2_MageFlow_Edit`) already exists in [`_archive/templates`](../../../../workflows/_archive/templates). 13.4 GB. | The best optional pick if speed matters; likely a lower quality ceiling |
| MiniMax H3 reference to video | Nothing to download; several reference images into one clip | A separate video test, not an image edit; it does not fit the one-loader V2 conversion |
| FLUX 3 Klein | A different look from the Qwen family | Gated download, 50 steps, no turbo; low priority |
| LongCat Image Edit | Shares our text encoder | 50 steps, no turbo; skip unless the others disappoint |

## Findings that shape the work (December 22, Harbor)

- All five chosen stock templates have one save node. Each has one
  `LoadImage`, except Qwen 2.1 (two, like the 2511 template our masters
  already adapt). Ideogram (26 nodes) and SenseNova (51) are flat graphs
  and need wrapping into a subgraph; the others already use one.
- Ideogram 4.6 is fully on disk. Qwen 2.1 needs its 7.9 GB model; the
  Turbo version 17.4 GB more; SenseNova its 27.1 GB base (the 8-step LoRA
  and the 9.5 GB prompt enhancer are on disk).
- `ST1_Qwen_B_Pose` (Qwen 2.1) and `ST2_MageFlow_Edit` were archived on
  December 22 only because the generator did not use them. They are
  starting points for NT2 and the optional Mage-Flow test.
- The generator names three engines in fixed lists (Qwen, FireRed,
  MiniMax: name patterns, `--engine` choices, prompt loops; about 15
  places). A candidate engine that reuses the Qwen prompt of the same
  item, declared in `workspaces.json`, needs those lists to read the
  configured engines instead. That is a small refactor of
  `comfy_workflows.py` and `source_naming.py`, which Beacon is also
  changing, so it waits for the gate.

## Tasks

- [x] **P2 ai** NT1 Look at the raw stock templates first. *Closed
  December 30: the user ran the stock templates by hand and the candidates
  are in daily use (see NT2's progress note).* Before
  wrapping anything, run each downloaded candidate's stock template in the
  base ComfyUI workspace on two or three identities and one edit prompt,
  and note obvious failures (identity, speed, VRAM). Download one model at
  a time, in candidate order. Write outputs only to a test folder.
- [x] **P2 ai** NT2 *Closed December 30: Qwen 2.1, Ideogram and
  SenseNova masters and `_V2` twins are built, deployed and in use; turbo
  against full quality moved to
  [SC10](../../2026-12-30-st-comfyui-tools.md#tasks).* Build an STx master for each candidate that passes
  NT1, starting with Ideogram 4.6. Follow the current masters: sampling in
  a subgraph, a turbo switch where the model has one, the standard size
  node, one `LoadImage`, one save node and a positive prompt node that the
  generator can patch. Name new masters `ST2_<Model>_Edit.json`.
  **Qwen Image 2.1 is a revival, not a new build** (user choice, Dec 22):
  `git mv` `workflows/_archive/templates/ST1_Qwen_B_Pose.json` back to
  `workflows/_templates/`, keeping its name and Git history. Then swap its
  model loaders to the Qwen Image 2.1 files (and the Turbo variant behind
  its turbo switch, if that candidate is downloaded). Bring it up to the
  current master conventions above. Moving it out of the archive is also
  what un-retires it: deploy removes workspace copies of any template in
  `workflows/_archive/templates/` (`archived_templates` in
  `comfy_workflows.py`), so no retirement list needs editing. The optional
  Mage-Flow test revives `ST2_MageFlow_Edit` the same way. Add each master,
  revived or new, to `V2_TEMPLATES` in `v2_workflows.py`, build its `_V2`
  twin, and settle the layout before generating at scale. Keep the raw
  stock template as its reference.
  *Progress (Dec 24, Harbor):* first masters built, ahead of NT1 at the
  user's request (the user had run the stock templates by hand):
  `ST2_Ideogram_Edit`, `ST2_SenseNova_Edit` and `ST2_Qwen21_Edit` (the
  revival, renamed by user choice) with `_V2` twins. Ideogram and
  SenseNova are wrapped into one subgraph that exposes the prompt, the
  AI prompt-rewrite switch (off by default: our prompts are too long for
  it), seed and model names; SenseNova also exposes negative prompt,
  self-correction (on) and turbo, and one seed now drives both of its
  pipelines. Qwen 2.1's prompt inputs come first (the generator patches
  `widgets_values[0]`/`prompt_1`) and its output size follows the input
  image. SenseNova's 4 MP resize was aligned to the standard size by the
  template rule; Ideogram keeps its stock stretch to multiples of 32, so
  944x1104 comes out slightly resized (check in NT1). Not yet in any
  workspace; the Qwen 2.1 Turbo switch waits for its download. Loaded in
  a ComfyUI frontend and converted to API prompts without errors; not yet
  rendered.
- [x] **P2 ai** NT3 Candidate engines in the generator (small change).
  Read the engine list from `workspaces.json` instead of the fixed lists. A
  candidate engine declares its template, reuses the Qwen prompt of the
  same item, limits itself to a named sample of Female `0_Edit` workflows,
  and routes only to Sovereign Test. Generated names follow the FireRed
  pattern (`Female_<Model>_Edit_<Name>.json`). Add focused tests for the
  routing and sample limits. Coordinate with Beacon before starting.
  **Stop and ask** if the change grows beyond the engine lists and
  routing.
  *Done (Dec 24, Harbor):* `qwen21`,
  `ideogram` and `sensenova` are engines in `source_naming.ENGINES`,
  configured under `engines` in `workspaces.json` with `phases`
  (`edit`), `heroes` (`Female`) and `workspaces` (`Sovereign Test`). An
  unconfigured engine builds nothing; `refresh` and `--engine both` stay
  Qwen and FireRed. Each engine has its own folder beside Qwen (see the
  FireRed engine folders, commit `9526f07d45`), and a new candidate
  workflow starts from its Qwen twin's input image. Focused tests cover the
  hero, phase and workspace limits and the twin input. Usage is in
  [workflows/README.md](../../../../workflows/README.md).
- [x] **P2 ai** NT4 Choose the sample. *Superseded (Dec 24, user):* the
  whole Female `0_Edit` series (45 workflows per candidate) instead of a
  sample, as the place to test how the existing prompts work with each
  model.
- *Moved December 30: the remaining measurements are
  [SC10](../../2026-12-30-st-comfyui-tools.md#tasks).* NT5 Generate, deploy to Sovereign Test and run the
  comparison. For each candidate, run the sample with the same inputs and
  seeds as the Qwen twins, in turbo and full quality where available.
  Record seconds per image, peak VRAM and the identity score from the
  likeness tooling, and lay the images out side by side.
  *Progress (Dec 24, Harbor):* generated and deployed to Sovereign Test
  (135 workflows, same inputs as the Qwen twins). The renders and the
  comparison are the user's next step.
  *Progress (Dec 30, Harbor):* the December 28–29 renders, the user's
  judgements and the timing estimates are in the
  [`0_Edit` engine report](../../../analysis/art-engines/2026-12-28-0-edit-engines.md).
  Still open: the whole-series VRAM and identity scores, and turbo
  against full-quality runs.
- *Moved December 30 to
  [PV5](../../2026-12-22-art-workflow-v2-prompts-prototype.md#transfers-from-the-candidate-templates-plan-december-30)
  (revisit in V3; keep plain Qwen).* NT6 Judge the results: adopt, keep testing or archive each
  candidate. An adopted model becomes a supported engine through its own
  change. Update the [template analysis](../../../art/template-analysis-findings.md)
  with the measured results.
  - Working direction (December 25, user; decided only after testing):
    Qwen 2.1 is expected to become the standard Qwen engine, renamed
    to plain `Qwen` with a `_V3` suffix. FireRed, Ideogram and SenseNova
    would serve special cases. The current Qwen 2511 templates stay as
    the comparison baseline until then, and are retired only if 2511
    does not prove better than 2.1. Sizing note: 2511 cannot follow
    the standard size. Its subgraph's `FluxKontextImageScale` has no
    settings and snaps to about 1 MP Kontext presets: a 1248×1664
    input comes out at 880×1184. Its encoder also scales its reference
    image to about 1 MP internally.
- *Moved December 30, with NT7a, NT7b, NT7d and NT9h, to
  [SC5](../../2026-12-30-st-comfyui-tools.md#tasks) (sizes per machine,
  1248x1664 as the shared default).* NT7 Re-assess image sizes for likeness and each phase.
  Today one standard size, `standardSize` 944x1104 in `workspaces.json`,
  drives everything up to the final upscale:
  - likeness pads originals to it;
  - `align_templates.py` sets the resize-to-total-pixels nodes to it;
  - Qwen's `FluxKontextImageScale` snaps 944x1104 to itself.

  The user found two problems with Qwen 2.1 (December 24). Its template
  has its own size selection, and with the default setting a 944x1104
  input comes out at a different size. Its `0_Edit` output at 1248x1644 is
  much better than at 944x1104.

  Steps:
  1. Record the actual output size of each engine's template for a
     944x1104 input.
  2. Compare same-seed `0_Edit` renders at 944x1104, at 1248x1644 and at
     one size in between. Record seconds per image, peak VRAM and the
     identity score.
  3. Propose the best size for each step: the likeness originals, `0_Edit`,
     the later phases and video input.

  **Stop and ask** before changing `standardSize` or the likeness size.
  Either change affects the derivative folders, input names, the video
  templates and the likeness design. The size decision itself belongs in
  the [likeness](../../../design/likeness-processing-future-state.md) and art
  design documents.

  **Sizing guidance (Harbor, December 24; input to the decision):**

  - *Three sizes, three jobs.* Settle each one separately:
    - **Source**, from likeness: big enough to carry identity detail.
    - **Working**, the generation size: sets the detail inside a scene.
    - **Master and delivery**: what the app ships for each device.

    One 944×1104 size now does all three jobs.
  - *Display targets.* Approximate panel resolutions:

    | Device and orientation | Card layout | Card size |
    | --- | --- | --- |
    | Phone, portrait | Card fills the screen width | About 1080–1290 px wide; at 3:4 that is 1440–1720 px tall, leaving about 40% of a 19.5:9 screen below |
    | Phone, landscape | Card on the left, sized by the screen height | About 1080–1290 px tall, roughly 810–970 px wide at 3:4 |
    | Tablet, portrait (iPad class) | Card fills the screen width | About 1640–2048 px wide |
    | Tablet, landscape | Card on one side | About 1640–2048 px tall |

    Filling a whole phone screen in portrait (about 0.46 aspect) would
    mean cropping or extending the art. Treat that as a layout choice
    with a background, not a separate art aspect.
  - *Delivery.* The largest real need is about 2048 px on the long side
    (a tablet in portrait). Ship tiers made from the master, not the
    master itself:
    - about 2048 px for tablets;
    - about 1536 px for phones;
    - about 512 px for lists and avatars.

    Compress them (ASTC in Unity). Larger images cost download size and
    texture memory on mobile without visible gain.
  - *Generation.* Your finding agrees with how these models work. An
    upscaler sharpens what is already there, but it can't recover
    identity detail the generation never drew. In a full-body,
    crouching or wide scene the face covers a small share of the frame:
    - at 1 MP it may be only about 100 px wide;
    - at 2 MP it is about 40% wider.

    So the working size should be set by how many pixels the face gets
    in the widest shot, not by the display size. Above an engine's
    trained resolution, models start duplicating limbs and making
    anatomy errors, so find each engine's ceiling by test, not by
    assumption. About 2 MP is the likely sweet spot to confirm.
  - *Aspect.* 1248×1644 is about 0.76, close to 3:4, not the current
    0.855. 1644 is not a multiple of 16; 1248×1664 is the exact 3:4 size
    on that grid. Settle the card art window's aspect first. Then
    generate slightly beyond it, so the final crop keeps the safe zone
    from the mobile spec (face and upper body in the top 60%).
  - *Source.* The likeness source should be at least the working size,
    so generation never starts from an enlarged copy. Originals are
    kept, so a new standard means regenerating the derived copies, not
    the photos. That is a whole-library rebuild step, gated by the
    likeness design.
  - *Candidate standard to test:*

    | Role | Size |
    | --- | --- |
    | Source and working | 1248×1664 (3:4, 2.08 MP) |
    | Master | 2× upscale to 2496×3328 |
    | Delivery tiers | 2048, 1536 and 512 px on the long side |

    Alternative: keep 0.855 at about 1248×1456. Compare both against
    944×1104 with the steps above.

  **User direction (December 24).** 944×1104 came from early, fragmented
  analysis: originals were cropped and padded to the size Qwen produced.
  The user accepts the following, if they are the right call:
  - rebuilding likeness and the Universes at a new size;
  - enlarging originals in likeness.

  The size should follow what has been learned since.

  **Harbor recommendation and order of work:**

  1. **Card art aspect (the user decides first).** Recommend 3:4:
     - it is close to the 1248×1644 that looked best;
     - it suits both phone layouts (in portrait, about 40% of the screen
       stays free below the card);
     - it is a common native shape for these models.

     The card frame then crops slightly inside it.
  2. **Engine size test (no Universe needed).** Pad and resize a few
     current Female and Sister inputs into ignored `tmp` at:
     - 944×1104;
     - 1248×1456;
     - 1248×1664;
     - one larger probe, such as 1440×1920 (2.76 MP), to find each
       engine's ceiling.

     Run the same-seed `0_Edit` and one wide or crouching scene on Qwen
     2511, Qwen 2.1 and FireRed. Score the outputs with the likeness
     tooling and judge them by eye. Record each engine's real output size
     and whether its template needs a fixed size, not a snap.
  3. **Survey the originals (read-only).** Find how many originals are
     already at least the chosen working height, and how many would need
     enlarging. For those, test the enlarging method on identity score:
     - a plain resize, which is safe but soft;
     - an AI upscaler, which is sharper but can invent facial detail and
       lower the identity score.

     Prefer the safe method unless the score holds.
  4. **Decide and write it down.** Record the standards (source,
     working, master and delivery tiers) in:
     - [likeness-processing-future-state.md](../../../design/likeness-processing-future-state.md);
     - the mobile spec in
       [comfyui-art-pipeline.md](../../../art/comfyui-art-pipeline.md);
     - the hero codex "Master Canvas" lines.

     Retire the conflicting 2:3 and 4:5 notes.
  5. **Code change (its own task).** Code currently assumes 944×1104 in
     several places. Make the derived size come only from
     `standardSize`:
     - the `944x1104` folder and file-name suffix;
     - `derivative_*` defaults;
     - `align_templates.py`;
     - the video template sizes;
     - `filename_node` naming;
     - test fixtures.

     Keep reading old-size names until the rebuild is accepted.
  6. **Rebuild.** Build a fresh Sandbox Universe at the new size through
     the likeness rebuild. Then regenerate the inputs, re-deploy and
     compare with the 944×1104 baseline. Production follows the existing
     whole-library rebuild plan.

  **Likeness size trial (December 24, Harbor).** The user asked to make
  the engine produce other sizes and test them on a small Universe.
  - Implemented (likeness side of step 5): `ST_STANDARD_SIZE=WxH`
    overrides `standardSize` for one run (sides must be multiples of
    16); `derivatives.SIZE` follows it. A Universe built with a
    non-default size gets a root `.standard-size.json` marker, and the
    derivative writer refuses to write a size that differs from its
    library's marker (no marker means 944×1104), so sizes never mix.
    Any `<W>x<H>` folder is treated as a derivative folder, never a seed
    or identity folder. `bin\likeness-perf.cmd run --standard-size WxH`
    sets the override for every step. Workflow generation, templates and
    `filename_node` are not changed yet.
  - Side effect, resolved: the head-crop minimum was 30% of the
    standard height, so 1248×1664 dropped 18 of the Duvals' 130 heads
    (source crops of 375–497 px, which 944×1104 enlarged 2.2–2.9× and
    1664 would enlarge 3.4–4.4×). The user wants head crops kept at the
    larger size when they are usable. `originals.head_crop_problem` now
    decides it: a crop below the 944×1104 bar of 331.2 source pixels is
    still refused. A crop between that bar and 30% of the larger
    height is kept only when its detail (Laplacian variance at 552 px
    high, `originals.head_detail`) is at least 30; otherwise the reason
    names the enlargement and detail. Every size up to 944×1104 behaves
    as before. Measured read-only on the Duvals trial's originals: of the
    18 dropped heads, 11 pass (detail 56–658) and 7 stay refused
    (7.3–27.5: motion blur or JPEG blocking at 3.4–4.4×). A 1:1 visual
    check of the 27.5 and 56 cases agreed. A fresh Duvals run with the
    gate has not been made.
  - Overnight run (December 24, user request):
    `sovfem-1209-s1248-20261224-01` builds the Sovereign Females at
    1248×1664 for the user to compare. Its preview started with the
    capped-minimum code; apply, receipt check and Gallery check start
    new processes after the detail gate, which decides head crops when
    they are written and checked. Compare
    across all workflows (including the older Qwen ones) against
    `sovfem-1209-l3-20261219-01`. It uses 3 workers, because a 4-worker
    start stopped on the memory guard (8.0 GiB free) before creating
    anything. Console log:
    `tmp\likeness-perf\overnight\sovfem-1209-s1248-20261224-01.console.log`.
    Result: every step exited 0 (preview 4,299 s, apply 5,175 s,
    receipt check 184 s, Gallery check 405 s). 3,610 originals; full
    3,527, chest 3,527, head 3,364 (3,396 in the 944×1104 Universe).
  - Sovereign Test on 1248×1664 (December 25, user request): its 389
    workflows that loaded the 944×1104 photos now load the 1248×1664
    versions from that Universe (Victorya Vale 344, Petra Cole 42, and
    Drakniss 3, whose photo is now named `maisie_savannah_…`). The 944
    inputs were removed from that workspace's input folder. A deploy with
    `ST_STANDARD_SIZE=1248x1664` set the total-pixel resize nodes of its
    1,786 FireRed, SenseNova and similar workflows to 1.98 MP; changed
    files were backed up first. Every image in the Sovereign Females
    input folders (`Angels`, `Models`, `Sisters`) was matched by image ID
    to its 1248×1664 full image and copied into the same folders under
    Sovereign Test (117 of 120). The three `catalina_moreno` images have
    no 1248×1664 version: she is in neither Universe. The global `photos` map and the other
    workspaces are unchanged. Caveats: the old Qwen templates'
    `FluxKontextImageScale` still snaps to about 1 MP, and a later
    Sovereign Test deploy without the override sets the resize nodes back
    to the 944×1104 size.
  - GUI wording (December 25): the Gallery and Review messages say
    "standard-size" instead of naming 944x1104, and the unused 176×220
    `people_gallery` thumbnail helper was removed (Gallery and Review
    thumbnails are 320×400 from `derivatives.thumbnail`).
  - Trial: `duvals-1205-s1248-20261224-02` at 1248×1664 with 3 workers
    (memory), so its timing is not comparable with the 4-worker
    944×1104 baseline `duvals-1205-l3-20261219-01`. All six steps passed
    (Universe build and check, preview, apply, receipt check, Gallery
    check). Results against the baseline:
    - the same 134 originals in the same folders (Nyxene 30, Drakness
      103, Review 1); equal retained sets;
    - every derivative is 1248×1664, in `1248x1664` folders with
      `_1248x1664` names;
    - full 134/134 and chest 133/133, but head 112 against 130;
    - sum of apply steps 224 s against 108 s (product staging 86 s
      against 62 s; fewer workers and 1.99× the pixels).
  - Fixed on the way: since `317ea3a683` (December 20), a rebase whose
    intake carries person markers stopped in the launcher on a relative
    import in `normal_rebase.py`. Run `-01` preserves that failure.
  - Workflow image sets (December 25, user request): beside the root photo
    the workflows load, each identity's input folder holds the 4–6 images
    the user works with. They are recorded in `workflows/workspaces.json`
    `workflowImages.sets` as size-free image IDs (seeded from the
    Sovereign Females input folders: 27 identities, 119 IDs), searched in
    `workflowImages.libraries` (the Sovereign Females Universe, then
    People). A workspace picks sets with `imageSets`: Sovereign Test and
    Sovereign Females get Angels, Sisters and Models; Angel Primes Angels;
    Drakn Sisters Sisters; Drakness only `Sisters/Drakness`. Sovereign
    Test has its own `standardSize` (1248×1664) and `imageLibraries`, so
    deploy and `sync-inputs` use that size without `ST_STANDARD_SIZE`.
    `sync-inputs` copies the sets and lists root files no workflow loads,
    files a set no longer lists and folders no set covers (Sovereign
    Females: `3d/`); only `-w WS --apply --prune` removes them, into the
    workspace backups. Residual: the global `photos` map still names the
    944×1104 root photos (and the old Drakniss name); deploy points a
    workspace's loaders at its own size when the image is there (NT7e).
  - [x] **P2 ai** NT7c Rebuild the People Universe at 1248×1664 (user's
    choice of when). Until then Catalina Moreno, who comes from People,
    has no 1248×1664 images in Sovereign Test.
    - Done (December 27): `people-1208-s1248-20261227-01`, 4 workers
      (`likeness-perf.cmd run ... --standard-size 1248x1664 --apply`).
      All six steps exited 0 (preview 926 s, apply 963 s). Against
      `people-1208-l3-20261219-01`: the same 991 originals in the same
      folders; full 879/879, chest 872/872, head 800 against 804 (the
      larger head minimum).
  - *Moved to SC5.* NT7d After testing, make 1248×1664 the global standard
    size and remove the 944×1104 inputs (preview of removals first).
  - [x] **P1 ai** NT7e Make the size switch configuration-only and
    reversible (December 25, user request). Derivative names end in
    `_<W>x<H>.png`, so "standard-size alignment" also points each loader
    at the same image in the target size: make aligns the repository to
    the global size; deploy aligns each workspace (generated, static and
    `_custom` workflows, never `zz_` folders) to its own size, only when
    that file is in its input folder or libraries, and reports the rest.
    No hard-coded 944×1104 defaults outside `DEFAULT_STANDARD_SIZE` and
    the configuration. Exit: a fixture workspace deploys 944 â†’ 1248 â†’
    944 back to identical loaders and resize values; reverting Sovereign
    Test is deleting its `standardSize` and deploying.
    - Done (December 25): `align_size` also calls `align_input`
      (`comfy_workflows.py`); `make` aligns new, rebuilt and twin
      workflows to the global size; deploy aligns the new, replaced,
      probed, static and `_custom` copies with an availability check (the
      repository `_custom` mirror follows only a file it already matched;
      otherwise "pull to save"). `image_preparation.py` uses the same
      size as derivatives. `SizeSwitchTests` covers the 944 â†’ 1248 â†’ 944
      round trip; 152 workflow and 174 preparation tests pass. Previews:
      `make` 0 changes (62,105 unchanged); Sovereign Test 5,046 aligned;
      Sovereign Females only 34 pending prompt refreshes, no size changes.
      `ST_STANDARD_SIZE` is documented in `bin\help.cmd` as trial-only.
      The old Qwen `FluxKontextImageScale` still snaps to about 1 MP
      (NT6 Qwen `_V3` replaces it).
  - [x] **P1 ai** NT7f Tie each workspace to Universes of its own size
    (December 25, user request). A workspace's size is its own
    `standardSize` or the global one; a Universe's size is its root
    `.standard-size.json` (none means 944×1104) and new Universes take
    the global `standardSize` (or `ST_STANDARD_SIZE` for a trial). Exit:
    deploy and `sync-inputs` refuse a workspace whose existing libraries
    were built at another size and name the Universe; derivatives and
    image preparation follow the global size.
    - Done (December 25): `workflow_images.require_matching_sizes` runs
      before any deploy or `sync-inputs` write; `cw.likeness_size()`
      drives `derivatives.SIZE` and `image_preparation.SIZE`. Sovereign
      Test no longer lists the 944×1104 People Universe (it was refused);
      add the 1248×1664 People Universe after NT7c.
  - *Moved to SC5.* NT7a Decide whether to keep the head and chest crops.
    They are not used for workflows; Gallery thumbnails use them, so
    they stay until this is decided.
  - *Moved to SC5.* NT7b Judge each derived image's fitness, not just its
    likeness score. First slice: a deterministic, read-only fit report
    per derivative (upscale factor, padding share of the canvas, face
    pixels at the target size, sharpness, clipping), which also serves
    step 3's survey of originals. GUI flags come after the report
    proves useful.
- [x] **P1 ai** NT8 Fix Qwen 2.1 invented backgrounds and align the
  candidate layouts (December 26, user report: Background failed while
  Background_Pose worked).
  - Cause: Qwen 2.1, Ideogram, SenseNova and MiniMax sample from a
    generated latent; the photo is only a reference. Prompt headers gave
    17 Qwen21 workflows denoise 0.9/0.95, which leaves noise on a blank
    canvas. `set_denoise` now forces 1 when no sampler starts from a
    `VAEEncode` (`starts_from_blank`); Qwen 2511 and FireRed keep the
    header value. Regression test added; 155 workflow tests pass.
  - Layout: the Qwen21, Ideogram and SenseNova `_V2` twins follow the
    `ST2_Qwen_Edit_V2` grid (loader, subgraph, save; queue, prefix,
    preview; notes left, Image Compare right). `v2_workflows.py
    templates --apply` carried it to the masters; `make --rebuild`
    rebuilt the 135 repository workflows. Deployed with `--mode rebuild`
    to Sovereign Test (135, inputs kept, workspace prompt edits backed
    up) and the six templates to Sovereign Test and Sovereign Females.
  - *Moved December 30 to [SC6](../../2026-12-30-st-comfyui-tools.md#tasks).*
    NT8a Partial denoise on Qwen 2.1 (user wants it at
    times). It needs an image-to-image start: a template option that
    feeds `VAEEncode(image_1)` to the sampler instead of the empty
    latent, then lets the header denoise apply. Design and test before
    use; until then Qwen 2.1 always runs at 1. The user is still
    testing denoise values (0.90/0.95 worked on photo-start templates).
- [x] **P1 ai** NT8b Qwen 2.1 Image Compare shows the queued image
  (December 27, user report: in folder-queue mode Qwen21 compared
  against the first selected image; Ideogram was correct).
  - Cause: the compare widget shows a linked node's own preview first.
    Qwen21's `image_a` came straight from the loader, whose preview the
    folder queue restores after queueing. Ideogram and SenseNova take it
    from their subgraph, which has no preview, so the per-run saved
    image shows.
  - Fix: both Qwen21 templates route `image_a` through a collapsed
    `RepeatImageBatch` (amount 1, an exact pass-through).
    `test_templates.py` now fails if any template's `ImageCompare`
    reads a loader directly.
  - The user's hand layout edits to nine V2 templates were pulled with
    `pull.cmd --only templates --force` and carried to the masters.
    The user chose to regenerate only Sovereign Test and Sovereign
    Females fully: `make --rebuild` for the `sovereign-test` and
    `sovereign-females` groups (all engines), then `deploy --mode
    rebuild` to both workspaces (inputs kept, backups under each
    `.sovereign\workflow-backups\20261227-01*`); templates went to all
    workspaces. Other groups keep their layout until their next rebuild.
  - [x] **P1 you** NT8c Confirm in ComfyUI (after a refresh) that a
    Qwen 2.1 folder queue compares each run against its own image.
    Confirmed by the user in the BC2 live checks (December 30).
  - [x] **P1 ai** NT8d Outputs from a root photo no longer go to
    `Unsorted` (December 27, user report). Sovereign Test held 440
    outputs under `sovereign-females\Unsorted\victorya_vale\...`: the
    workflows load the root photo
    `victorya_vale_image_7527116104757984298_1248x1664.png`, which has
    no `<Category>/<Folder>` in its path.
    - Fix (fixture-tested, not yet installed): the filename node now
      looks in the inputs for the one category holding the person's
      folder (`Models/victorya_vale`). It stays `Unsorted`, with the
      existing warning, when there is none or there are several. Petra
      also resolves to `Models`, so the Sarazin hero files under
      `Models/Sarazin`.
    - Installed (December 27) with `comfy-nodes --apply` in all eight
      V2 workspaces. The user chose a fresh start: all 630 Sovereign
      Test `0_Edit\background\qwen21` outputs from the broken batches
      (471 `Unsorted` Victorya, 159 Angels) were deleted and the queue
      cleared. Remaining: the user restarts ComfyUI, hard-refreshes and
      requeues; confirm new root-photo outputs land under `Models`.
    - Confirmed (December 30): Sovereign Test's outputs have no
      `Unsorted` folder any more; `sovereign-females\Models` holds 79
      outputs, all made since December 28 (for example
      `Models\petra_cole\0_Edit\background\...`). The top-level
      `Unknown` and `molly_duval` folders are from the December 29
      engine tests on uploaded and chain images, not root photos.
  - [x] **P1 ai** NT8e The folder queue no longer queues the wrong tab
    (December 27). Batches were started in several Qwen 2.1 background
    tabs within seconds of each other. ComfyUI queues whichever tab is
    active, so the remaining images of each batch were queued as the
    next tab with its default image (Victorya).     Of 1,191 jobs, 932 were
        Victorya; the user approved removing the 461 still
    pending, leaving the 102 correct Angels jobs.
    - Fix (fixture-tested; installed with NT8d): a batch stops with a
      notice once another tab becomes active, and only one folder queue
      runs at a time. Batches still need their tab kept open; NT11
      removes that limit.
    - Confirmed by the user in the BC2 live checks (December 30).
- [x] **P2 ai+you** NT9 *Closed December 30: NT9a and NT9b done; NT9c
  moved to PV5, NT9d and NT9e to the branch-close workspace refresh
  below, NT9f, NT9g and NT9i to
  [SC9](../../2026-12-30-st-comfyui-tools.md#tasks), NT9h to SC5.* Remaining follow-ups (December 27, user request
  to list them as open tasks).
  - [x] **P1 ai** NT9a After NT7c, add the 1248×1664 People Universe to
    Sovereign Test's `imageLibraries`, then deploy and `sync-inputs`, so
    Catalina Moreno gets her 1248×1664 images.
    - Done (December 27): `sync-inputs --apply` copied her 3 set images
      (116 present, none missing at 1248×1664; nothing pruned). Deploy
      preview: 5,046 aligned, nothing to change. The live
      `ST2_Qwen_Edit_V2` template differs only in its subgraph
      definitions (ComfyUI re-save slot numbering); its nodes match.
  - [x] **P2 ai** NT9b Beacon confirms the regenerate and redeploy at
    `bfd2e257d4` (collaboration question Q-9ef732fda074-5). The user
    copies the 1248×1664 Sovereign Females Universe to Beacon by hand.
    - Done (December 28, Beacon's answer merged in `6c60c0dd92`): 0
      rebuilt, no size refusal (both Universes already copied), 0 stale
      after deploying. Beacon runs Sovereign Test at 944×1104 through a
      per-machine size setting.
    - Branch close (December 28, user): this branch now closes only
      after NT10's in-place upgrade, NT11 and NT12 bring every
      workspace, the two Viper installs included, onto the same nodes,
      tabs and ST templates.
  - *Moved to PV5.* NT9c Rename Qwen 2.1 to plain `Qwen` with a `_V3`
    suffix when NT6 adopts it (the AI makes the change).
  - *Moved to the branch-close workspace refresh.* NT9d Rebuild the other groups' layouts when the user
    chooses (`make --rebuild`, then deploy). It touches about 39,500
    Qwen, 21,700 FireRed and 960 MiniMax workflows; the changes are
    layout only.
  - *Moved to the branch-close workspace refresh.* NT9e Deploy the 15 pending Sovereign Males prompt
    refreshes.
  - *Moved to SC9.* NT9f Decide whether Sovereign Females also gets the
    candidate engine workflows (today only Sovereign Test has them).
  - *Moved to SC9.* NT9g Decide whether to prune Sovereign Females `3d/`
    (`sync-inputs -w "Sovereign Females" --apply --prune` moves it into
    the workspace backups).
  - *Moved to SC5.* NT9h With NT7d, point the global `photos` map at the
    1248×1664 root photos and the current Drakniss photo name.
  - *Moved to SC9.* NT9i Confirm deleting the scratch folder
    `tmp\harbor-test-1248`.
- [x] **P2 ai+you** NT10 Convert older workflows to the candidate engines
  (December 27, user idea for the next branch). From any install's
  workflows (ComfyUI Desktop, ViperUI or another folder), take each older
  workflow's prompt and selected image and build a new workflow from
  each chosen template (Qwen 2.1, Ideogram, SenseNova, Qwen 2511 V2 and
  so on), whatever engine the source used. Today the `_custom` folders
  hold 47 workflows in Sovereign Test, 43 in Angel Primes, 21 in Drakn
  Sisters and 1 in Sovereign Females.
  - Approach: a command-line converter with preview and apply first, then
    a GUI on top. Read the prompt from the prompt subgraph node or the
    text encoder, and the image from the single loader. Reuse the
    generator's prompt injection, size alignment and V2 naming rather
    than a second builder. Never change the source files; list anything
    it cannot read (several loaders, an unknown prompt node).
  - GUI: a folder picker for the install, a folder tree with "all" or
    chosen subfolders, the target templates as checkboxes, and a preview
    table (source, prompt, image, target) before writing.
  - Decide first: where converted workflows go (a folder per engine in
    the workspace, or `workflows/_custom` in the repository); what to do
    with settings the template lacks (LoRAs, seed, denoise); and whether
    a workflow with several images is converted or reported.
  - **Upgrade to the standard template** (December 28, user; required
    before this branch closes). An upgrade tool or tab (for example
    "ST Upgrade") converts older workflows in an install to the current
    standard Qwen V2 template, keeping each one's prompt, image and
    output naming. The same tool applies the V3 templates later.
    - Decided (December 28, user: option C): upgrade in place by
      default, saving the original first to the install's
      `.sovereign\workflow-backups\<run>\` (as deploy does). A choice in
      the UI overrides this and writes a separate copy instead. The same
      choice can save a copy built from another engine's template, for
      a prompt the user wants to tweak for that engine (an exception to
      NT12's queue-time composition; a saved engine copy is used
      directly, per NT12's rule). Preview first; unreadable workflows
      are listed and left unchanged.
    - `_raw` folders are never upgraded, rewritten or pulled, in any
      install the ST tools touch (December 28, user; ST workspaces,
      ViperUI and the general ComfyUI install). They hold renamed but
      unmodified downloads (marketplace templates and workflows), kept
      as originals to start from; some may later become official ST
      templates. Deploy and pull already skip them (regression test
      `test_raw_originals_are_never_changed_or_pulled`); the upgrade
      must too. Other `_` folders (hand-curated snapshots of Female
      workflows) are upgrade candidates.
    - Survey (December 30, Harbor, read-only, prompts not read): 150
      `_` workflows in the ComfyUI Desktop installs (Viper excluded)
      plus 49 very old ones the user copied into Sovereign Test
      `_originals` (42 Qwen, 7 FireRed in `9_Heroes`, all standard with
      one loader). Their prompt subgraphs match today's templates; hand
      edits are only prompt, negative, image, denoise and seed. Many
      names have no engine word and many outputs no person, so the
      engine is told from the model (one registry, `workspaces.json`
      `engines.<engine>.models`). Reported, not upgraded yet: two
      workflows with two loaders and text-to-image ones (no V2 text
      template).
    - Decided (December 30, user): follow the generated layout. A
      workflow's own engine is rebuilt on its standard template: Qwen in
      place; another engine moved into `<folder>/<engine>/` (FireRed
      beside Qwen ones in `9_Heroes` goes to `9_Heroes/firered/`), the
      original backed up first. Other engines ticked in ST Upgrade get
      copies in the same layout; a Qwen copy of a FireRed workflow goes
      in the main folder (`Drakness_Qwen_Elegant.json`). Copies already
      there are skipped unless the user ticks replacing them (backed
      up). The moved FireRed workflow keeps its own hand-tuned prompt
      (no second identity lock); its Qwen copy starts from that prompt
      with the template's negative, since FireRed has none.
    - Built (December 30, Harbor; fixture-tested, not yet installed or
      browser-checked): the ST Upgrade sidebar tab
      (`filename_node/web/upgrade_panel.js`, planning in
      `web/upgrade.js`, rebuilding in `compose.js` `upgradeWorkflow`)
      and the `/sovereign/upgrade` route (`filename_node/upgrade.py`),
      which backs up into `<install>/.sovereign/workflow-backups/<run>/`
      before writing or moving and refuses `_raw`, `_templates` and
      `_archive`. Deploy publishes the Qwen stage templates
      (`qwenTemplates`) in the engine choices. Next: install, restart
      Sovereign Test, preview and apply on `_originals/9_Heroes`.
    - Decided (December 30, user): a hand-made name without an engine
      word that follows its folder (`0b_Background/0b_Background_Basic`,
      `Edit_0b_Background_Bare`, `Alpha_1_Prime`; all 319 `_custom`,
      `_originals` and `_dynamic` names checked do) is read as the stage
      plus a variant: an engine copy is named
      `0b_Background_FireRed_Basic.json`, and the output's engine folder
      goes right after the folder's own name with the render folder
      below it as `{variant}` (`.../0b_Background/{engine}/{variant}/`,
      variant `Basic`). The standard (Qwen) workflow keeps its name
      without an engine word, so a later change of standard engine
      renames nothing, while its output still names the engine. Applied
      to upgrades, composed copies and workflows queued as they are.
    - Closed December 29 (user: "the upgrade seems to work and will test
      it out more later, but close that for now"). ST Upgrade was
      installed and used on `_originals/9_Heroes`, and batches of the
      upgraded heroes ran on engines that had no upgraded copy. Further
      testing is the user's, as they use it; V3 templates use the same
      tool later.
- [x] **P2 ai+you** NT11 Batch-queue GUI for a running workspace
  (December 27, user idea). Read the install's workflow tree and its
  input folders, then queue a chosen set: input images (for example
  4 from `Models`) × workflows (for example `0_Edit/0b_Background`) ×
  engines (Qwen, Qwen 2.1, SenseNova, Ideogram). Show the job count
  and an estimated time (from NT5's timings) and ask for confirmation
  before queueing.
  - Closed December 30 (Beacon, BC5; user choice): the remaining live
    checks below (a real queue run, the full ST Jobs route, large-batch
    confirmation) were completed in BC2; follow-ups are SC1 to SC11 in
    the [ST ComfyUI tools plan](../../2026-12-30-st-comfyui-tools.md).
  - Builds on the ST Folder Queue button
    (`filename_node/web/folder_queue.js`). It sets the loader to each
    image and queues, so each job records its real input path; it is
    capped at 10 images per character.
  - Main design choice:
    - (a) A panel inside ComfyUI (a frontend extension like the folder
      queue). It loads each workflow and queues it; subgraphs and
      custom nodes work as they do by hand.
    - (b) An outside web page that posts to ComfyUI's `/prompt` API. It
      needs each workflow converted to the API format, which subgraphs
      make harder, and it must find the workspace's port to tell
      whether it is running.
    - Harbor leans to (a) for queueing, with (b) only for read-only
      browsing.
    - Evidence from NT8e: queueing through the browser depends on the
      active tab. Either option should build each job with its image
      already set and submit it directly, independent of which tab is
      showing.
  - Decide first: where the GUI lives; the largest batch allowed; and
    whether ViperUI needs support.
  - Target use cases (December 27, user): (1) every Qwen 2.1 workflow
    under `0_Edit/0b_Background` for all Models, Angels and Sisters
    images; (2) all Models images through every workflow under
    `0_Edit` and its subfolders. Each case is one selection and one
    confirmation, not one tab per workflow.
  - First cut, option (a), implemented and installed (December 27; user:
    start now). The **ST Batch** sidebar tab
    (`filename_node/web/batch_queue_panel.js`, logic in
    `web/batch_queue.js`) offers input-image folders (several at once),
    the per-character cap, runs per image, a workflow folder (its
    subfolders included) and engine checkboxes. Preview shows the
    workflows and the job count; Queue all asks once, then loads each
    workflow into one reused "ST Batch" tab, sets its image and queues.
    Leaving that tab, a refused job or Cancel stops before the next job;
    a workflow without exactly one image loader is skipped and listed.
    Tests: `tests/batch_queue.test.mjs` (run by `test_naming.py`).
    Installed in all 8 V2 workspaces with `bin\comfy-nodes.cmd --apply`.
    Live check (Sovereign Test, read-only): the tab appears, and Preview
    for use case (1) with images from Models, Angels and Sisters gives
    8 workflows × 119 images = 952 jobs; nothing was queued.
  - Command-line entry implemented and installed (December 27):
    `bin\batch-queue.cmd -w "WS" --images Models Angels Sisters
    --workflows Female/0_Edit/background --engines qwen21` (`--list`
    shows the folders; `--cap`, `--runs`, `--url`). It previews from the
    workspace's saved workflows and inputs, using the same selection as
    the panel. `--apply` checks that the ComfyUI at `--url` uses that
    workspace's input folder, posts the plan to the node's
    `/sovereign/batch` route (`filename_node/batch.py`), and the open
    browser's ST Batch panel confirms and queues it as above, then
    reports queued, skipped and stopped back to the command line. With
    no open browser it is refused; if no browser claims it within 60 s,
    it is withdrawn. `--yes` (December 29, for unattended runs) marks the
    plan approved so the panel skips its confirmation; a batch over the
    large-batch limit still asks. Installed; takes effect after a
    ComfyUI restart and browser hard refresh, not yet verified live.
    Tests: `tools/workflows/test_batch_queue.py`
    (selection, Python/JS parity through Node, the batch board and the
    command line against a stub server; in `bin\test.cmd`). Live preview
    (Sovereign Test, read-only): use case (1) gives 952 jobs, as the
    panel does; use case (2), Models × `Female/0_Edit`, gives
    180 workflows × 23 images = 4,140 jobs. `--apply` has not been run
    against a live workspace; the routes need a ComfyUI restart.
  - Queue statistics and panel upgrades implemented and installed
    (December 28; user: build all, engine-aware). A new **ST Jobs**
    sidebar tab (`web/jobs_panel.js`, summary in `filename_node/jobs.py`
    behind the `/sovereign/jobs` route) shows running and waiting jobs,
    what is waiting by engine, stage and person, batches (split where
    queueing paused for more than 2 minutes), the last finished and
    next jobs, and recent timings by engine and by stage and engine. It
    estimates the time left and finish time only from the same stage
    and engine, then the same engine (3+ jobs each); other engines are
    counted as untimed, never borrowed. A ComfyUI started before the
    route was installed gets a light summary from ComfyUI's own
    `/api/jobs` (`web/jobs_view.js`: counts, batches, recent jobs and
    timings, without the waiting breakdown or estimate). ST Batch now
    multi-selects workflow folders (as does `--workflows`), uses real
    buttons (shared `web/st_ui.js`) and adds a per-engine time estimate
    to Preview. Tests: `JobsTests` in `test_batch_queue.py`,
    `tests/jobs_view.test.mjs` and `tests/batch_queue.test.mjs`.
    Installed in all 8 V2 workspaces. Performance (Sovereign Test,
    Angelica Qwen 2.1 queue, December 28): 33–37 s per job from 08:45
    to 11:30, GPU-bound (RTX 5080 at 100%, 13.8 of 16.3 GB); closing
    VS Code made no measurable difference; later deluxe "Seated" jobs
    took 47–56 s. Live light summary read-only: 1,160 waiting in
    3 batches, in 127 ms.
  - Remaining: a real queue run accepted by the user (panel and
    command line); the full ST Jobs route, ST Batch estimates and
    `--apply` after a ComfyUI restart once the current queue is empty;
    a confirmation for large batches; ViperUI support (now part of
    NT12).
  - Decided (December 28, user): no hard ceiling on batch size. Queue
    all asks a second, explicit confirmation when a batch has more than
    500 jobs or more than 8 hours estimated. Built December 29 (user:
    "just so I am aware I don't make a mistake and queue so many
    items"): ST Batch's Queue all, its command-line `--apply` and ST
    Queue ask this second confirmation (`batch_queue.js`
    `largeBatchWarning`, `queue_common.js` `confirmLarge`, using ST
    Jobs' timings); a declined command-line batch reports it. Node
    tests pass; effective after each ComfyUI restart.
- Build outline for NT10 and NT11 (December 27; user: build on the next
  branch, in this repository under `tools/workflows`, reusing the
  generator). The user wants it for ViperUI as well, including video and
  any older template, with a chosen output folder. The subfolder layout
  follows today's pattern (folders by template; originals stay Qwen V2)
  until V3.
  - Survey (read-only, December 27). There are 154 `_custom` workflows
    across the Comfy installs and 2,677 in `B:\Viper-Desktop\Viper-Installs`
    (`Viper UI`, `Viper VUI`), 147 of them MiniMax video. Nearly all have
    one image loader and one of a few shapes: the stock Qwen 2511
    subgraph, the flat `TextEncodeQwenImageEditPlus` graph, the
    generated V2 shape, a few `CLIPTextEncode` graphs and MiniMax video.
  - Slices (estimated effort):
    1. An inspect command (read-only): each workflow's shape, prompt,
       image and settings, plus what it cannot read (about 1 day).
    2. A convert command: a source folder or subfolders, any template
       files (repository or Viper `_templates`, video included) and an
       output folder. Preview by default; `--apply` writes; the sources
       are never changed (about 1–1.5 days).
    3. A sample local web GUI over slices 1–2 (about 1–2 days).
    4. A batch queue through the ST extension (NT11 option a), from
       the command line and the GUI (about 2 days).
  - First testable cut: slices 1–3. Video converts only where a matching
    video template exists.
- [x] **P2 ai+you** NT12 Choose the engine when queueing, in any install
  (December 28, user direction; not built). Target: a prompt plus an
  image plus an engine template makes a job at queue time, so
  per-engine workflow copies need not be generated in advance.
  - Closed December 30 (Beacon, BC5; user choice): slices 1 to 4 are
    built and installed in every install; the live composed-job and
    `_custom` Qwen 2.1 checks were completed in BC2, and BC4 closed the
    older workspaces' missing images. Follow-ups are in the
    [ST ComfyUI tools plan](../../2026-12-30-st-comfyui-tools.md) (SC11, one
    ST Queue tab) and the
    [V2 prompts prototype plan](../../2026-12-22-art-workflow-v2-prompts-prototype.md)
    (PV1 to PV6).
  - ViperUI's role. `B:\Viper-Desktop\Viper-Installs` holds the user's
    private, multi-purpose installs: older workflows copied from ST
    workspaces and hand-curated variants. Tools may process them
    locally, but never bulk-read their prompts or copy prompts or
    workflows into the repository; reports give counts, paths and
    structure only. Goal: the ST and Viper installs share the same
    custom nodes, tabs and ST templates.
  - Rule: if a pre-generated workflow exists for the chosen engine, use
    it directly; otherwise build the job from the prompt source and that
    engine's template in the install's `_templates`, using the
    generator's rules (prompt, image, output naming), with a parity
    test against the generator. A source whose prompt or image cannot
    be found reliably is reported, not guessed.
  - Slices:
    1. The tabs work from the install they run in (its own workflows,
       inputs, outputs and `_templates`), not ST-only paths. Add the
       two Viper installs to `workspaces.json` as **push-only**
       workspaces: deploy, `comfy-nodes` and template pushes keep their
       ST templates, custom nodes and Female workflows in sync (as in
       Sovereign Test), but `pull` never copies any of their `_` folders
       (`_custom`, `_templates` or others) into the repository. This
       needs a new pull opt-out setting, refused by pull and tested;
       today every active workspace's `_custom` is pulled. Viper is
       always push-only (December 28, user): anything to be pulled is
       reworked in a general ComfyUI install instead.
       - Built and applied December 28: `pushOnly`, per-workspace
         `installsRoot`/`inputsRoot` (install, backups, inputs and
         `sync-inputs` follow them; overlap-checked), pull skips
         push-only workspaces and refuses them by name,
         `--prune-customs` never retires their `_custom`; tested in
         `test_comfy_workflows`. `Viper UI` and `Viper VUI` are active,
         `templates`/`v2`, homes of `sovereign-females` with the Sovereign
         Females image sets (December 28, user: "we don't want it to
         fall behind"; plain Female deploys include them).
         Applied with the user's full-replacement approval: 14 node files
         each; templates (VUI 19 new; Viper UI 15 replaced, 4 aligned);
         Female `--mode overwrite` (Viper UI 2,086 replaced and converted
         to V2, 853 moved, 5 retired, 268 new; Viper VUI 2,354 new;
         backups under each install's `.sovereign`); input sync copied
         the one available image and 119 image-set files each (no
         prune). Remaining: restart both Viper ComfyUI instances; the
         tabs' own-install paths are covered by slices 3-4.
    2. A `workspaces.json` setting per workspace, and per stage where
       needed, for whether engine variants are pre-generated, and which
       engines are offered or pre-selected (for example FireRed only in
       some stages).
       - Built (December 28): `workspaces.<ws>.engineChoices` with
         `pregenerate`, `offer`, `preselect` and per-stage `byStage`
         overrides (stage value wins; unset keeps everything, as
         before). Validation: known engines and stages, `qwen` always
         pre-generated, preselect within offer, offer within
         pregenerate (offering more needs slice 3). Deploy skips
         engines a stage does not pre-generate and writes the resolved
         choices to each install's `ComfyUI/user/default/
         st-engine-choices.json`; ST Batch offers and pre-ticks engines
         per workflow stage from it, and `batch_queue.py` defaults to
         the pre-selected engines and refuses ones not offered (JS and
         Python parity tested). Installs need a deploy, `comfy-nodes
         --apply` and a restart.
       - Values (December 28, user: offer everything, pre-tick Qwen;
         "Where we have something setup to offer multiple engines -
         pre-select them in those places if we can ... qwen21 provides
         a solid baseline as a default"): a top-level `engineChoices`
         layer (applies to every workspace, overridden by a
         workspace's own) pre-selects `qwen`; Sovereign Test's `edit`
         stage, the only place Qwen 2.1 exists, pre-selects `qwen21`.
         When no pre-selected engine has workflows under the chosen
         folders, Qwen is ticked (JS and Python, tested).
    3. Queue-time composition in ST Batch: workflows or prompt sources
       × images × engines, falling back as in the rule above.
       - Built December 28 (user: "Go ahead with slice 3"): composition
         from the workspace's **Qwen workflows** (prompt sources need
         no workflow and are left for slice 4/V3). An image engine
         with one stage template that is allowed in the workspace is
         composable: FireRed everywhere; Qwen 2.1, Ideogram and
         SenseNova in Sovereign Test. Deploy publishes the rules and
         the workspace's megapixels in `st-engine-choices.json`;
         `engineChoices.offer` may now name a composable engine it
         does not pre-generate. ST Batch and `batch_queue.py` list an
         offered engine's missing copy where it would be installed
         (marked `*`); `filename_node/web/compose.js` builds it at
         queue time from the Qwen workflow and the install's
         `_templates` V2 template, as `build_from_master` and the V2
         conversion do; an installed copy always wins; a hand-edited
         prefix is refused, not guessed. Tests: JS/Python selection
         parity, Node edge cases (`compose.test.mjs`) and a parity
         check of composed jobs against 200+ generated engine
         workflows in single- and multi-hero layouts (all Qwen 2.1,
         Ideogram and SenseNova; a FireRed spread). Known difference,
         accepted: where a Qwen scene is its folder's base render, the
         generator gives the engine copy a subsection and composition
         does not (renders land one folder up).
       - Open for the gate below: the live Sovereign Test proof
         (composed and pre-generated jobs queued side by side) waits
         for its running queue to finish.
    4. An **ST Queue** for a single workflow the user is editing (a tab
       or a custom node): choose engines and images and queue it, with
       the same composition. ST Batch remains for whole stages.
       - Design (December 28, user approved): a **tab**, not a node, so
         it captures the graph once and submits each job itself
         (immune to the active-tab problem of NT8e). Workflow source:
         the **current open workflow**, or **pick a folder, then one or
         more of its workflows**. Then inputs (multi-select, as in ST
         Batch), engines (checkboxes; slice 2 settings decide what is
         offered) and a preview before queueing. ST Batch stays
         folders-only and is not extended. Engines use the slice 3
         rule; a hand-edited workflow whose prompt cannot be located
         reliably is reported, not guessed. Build order: slice 2,
         slice 3, then this (user chose the plan order over an early
         inputs-only version).
       - Built December 28 (autonomous run the user authorized: "move
         onto next slice when done"): the **ST Queue** sidebar tab
         (`web/single_queue_panel.js`; logic `web/single_queue.js`,
         Node-tested by `single_queue.test.mjs`). Picks are grouped by
         Qwen workflow, engines by checkbox. The open workflow is
         queued as it is, unsaved edits included; a Qwen one with
         unsaved edits has its composable engines composed from the
         open graph rather than the installed copies. ST Batch's
         reading and queueing moved to `web/queue_common.js`, shared
         by both tabs with one queueing lock. No command-line driver
         (ST Batch keeps `batch-queue.cmd`). Not yet verified in a
         browser: needs a ComfyUI restart, which waits for an idle
         install.
       - Found by the composition parity test after the December 28
         data regeneration: `refresh` made and deployed Qwen, FireRed
         and MiniMax only, so the 123 Female Qwen 2.1/Ideogram/SenseNova
         copies kept the old Bust wording. Fixed: `refresh` with no
         `--engine` now includes every configured candidate engine
         (only for groups holding its workflows) and accepts one by
         name; the copies were remade and deployed. Hand-curated
         `_custom` workflows were left as they are.
  - Gate: prove queue-time composition on Sovereign Test (outputs
    matching the pre-generated workflows of the same engine) before
    deciding to stop pre-generating non-Qwen variants. Qwen stays the
    stored default for now. NT10 conversion then narrows to saving
    files on request, for hand editing or installs without the nodes.
  - Direction for V3 (December 28, user): keep the nodes, tabs and
    naming independent of ST workspaces and filenames, so the V3
    templates can take injectable pieces (poses, backgrounds and other
    aspects) chosen in ComfyUI or by the client GUI/CLI. Aim: remove
    the per-pose duplication and make backgrounds dynamic across all
    workflows. Both modes stay supported: pre-generated, curated
    workflows where needed, and parameter-driven composition otherwise.
    V3 template work is the next stream; this is its starting brief,
    not an NT12 exit criterion.
    - Poses injected at queue time also make pose wording tunable per
      engine (December 29, user): the `3QG` wording, tuned for plain
      Qwen, barely turns Qwen21. With injected poses, one wording edit
      reaches every workflow, and any pose can be used in any workflow
      rather than only where a pose file was pre-generated.
  - V3 image templates all carry Compare Images (December 29, user):
    the older Qwen image templates (`ST1_Qwen_A_Pose`, `ST2_Qwen_Edit`,
    `ST3_FireRed_Final`, `ST4_Qwen_Polish` and their `_V2`) predate a
    working ImageCompare, so ST Live shows only their input and output.
    Every V3 image template should include it (input against output);
    video templates are exempt. ST Live's "Images and prefix" view
    already frames it wherever it exists. V3 brief, not an NT12 exit
    criterion.
  - General `ComfyUI` install (December 28, user):
    `B:\Comfy-Desktop\ComfyUI-Installs\ComfyUI`, a SFW place outside
    Sovereign Test for trying new templates, under the normal push/pull
    rules (pullable, unlike Viper). User decision: make it a
    `sovereign-females` home with the Angels, Sisters and Models image
    sets, so it has an end-to-end set to try raw templates and `_custom`
    prompts against new engines; plain `pull` may mirror its `_custom`.
    Registered and applied December 28: 14 node files, 19 templates,
    2,354 Female workflows (all new; its 29 `_raw` and 1 `_custom` files
    untouched), 119 image-set files plus 1 workflow image into
    `ComfyUI-Inputs\ComfyUI`; a second preview reports everything aligned.
    Its Comfy Desktop entry was switched from the shared folders to
    `ComfyUI-Inputs\ComfyUI` and `ComfyUI-Outputs\ComfyUI` (the original
    `installations.json` is backed up under the install's
    `.sovereign\desktop-config-backups`).
    - *Part of BC2 (December 30).* User: restart the ComfyUI install (and both Viper installs) to
      load the ST nodes, tabs and folders; confirm the folders in its
      Desktop settings.
  - Female `NOT FOUND` inputs (December 28, user decision: report fix
    plus reset). 70 Female video workflows load the Scene still they
    animate (`Female_Qwen_Scene_..._00001_.png`), which exists only
    after that Scene is rendered, and the Prime Custom video loads the
    explicit `CHOOSE_PRIME_CUSTOM_IMAGE.png`; `sync_inputs` now lists
    both as placeholders (not chosen or rendered yet), tested. 40
    Female Alpha 2 Bare and Footwear Prime workflows still loaded a
    stale `Female_Qwen_Alpha_1_Prime_00020_.png` that exists nowhere;
    they were reset to the standard `Female_Qwen_Alpha_2_Bare_00001_.png`
    placeholder in the repository (40) and every Female home (40–42
    each, generated files only, installed copies backed up). Every
    Female home now reports 0 not found.
    - [x] **P1 ai+you** BC4 Close on this branch (December 30, user: "Close
      here"; was parking): older workspaces
      (Drakness, Angel Primes, Drakn Sisters, Drakn Bound, Sovereign
      Females, Sovereign Males, Sovereign Territories) still load real
      chosen images that no longer exist anywhere searched (about 66
      names); decide per workspace whether to re-choose, reset or retire.
      Done December 30 (Harbor; user: "I don't need to confirm the image
      switches, just do it"). The `sync-inputs` preview found 77 names
      in 1,166 loader references, and no older render survived under any
      counter. Fix, by rule: a photo renamed since (same library ID)
      points at its new name (`facebook_…7519498299365056847.jpg`,
      `drakness_image_…7500527121164427158.jpg`, `angelica_image_…`,
      `sophie_image_…`, `drakniss_image_…`); a generated workflow gets
      its configured default (the stale dragon and Drakn Bound Primes,
      still holding the template's sample photo, now load their own
      placeholder); a hand-made workflow whose render is gone loads its
      hero's `Alpha_1_Prime_00001_` placeholder; the brand stills, the
      collage, a screenshot and an unmatched `various_image` get a
      `CHOOSE_` or Prime placeholder. 232 installed copies were changed
      (each backed up, run `20261230-004500-842376`) and 120 tracked
      copies (`_custom`, `drakn-bound`, `elder-dragons`). Generated video
      and brand workflows whose still comes from the prompt's `Source
      image:` header or the configured collage keep that name in the
      repository (make writes it back), so only their installed copies
      changed. `sync_inputs` now also reports a `workspaces.json` photo
      that was never chosen (`angelo_photo_944x1104.png`, the male angels
      and Male; user: "if those workflows for Males are all placeholders
      that's fine") as a placeholder (tested). Afterwards every
      workspace reports 0 not found; the 5 renamed Angel Primes photos
      were copied into its input folder.
  - [x] First-class `{engine}` and `{variant}` in the filename prefix
    node (December 29, user chose option b; build after the data
    regeneration commit). Implemented December 29 (Harbor; fixture
    tests; installed by the refresh and `comfy-nodes`, visible after each
    install restarts): 10-value node, 13 outputs (`summary` feeds the
    "Resolved filename values" preview), seven layouts, deploy upgrades
    8-value nodes and remaps links by output name; an engine word must be
    in `source_naming.ENGINES`. Details: the
    [node README](../../../../prototypes/comfy-filename-naming/README.md).
    Today Qwen renders sit directly in the stage
    folder while other engines add a folder (`themes/qwen21/Alchemist`),
    a mixed structure. Design agreed:
    - New `engine` and `variant` fields; tokens `{engine}` (lowercase
      folder id, `qwen21`) and `{Engine}` (label word, `Qwen21`).
      `stage` no longer carries the engine folder or the render
      variant, and `label` no longer starts with the engine word; an
      empty `{variant}` drops its path segment. A template without an
      engine token keeps today's behaviour; a blank `engine` is derived
      from the old positions.
    - Default custom template places the engine after the stage
      (`{stage}/{engine}`); a preset with `{stage}/{engine}/{variant}`
      and engine-first presets let the user compare. Every preset
      contains an engine token so renders are always grouped by engine.
    - Engines come from configuration, so a new engine needs no code
      change. The generator and V2 converter fill `engine` and
      `variant`; queue-time composition sets only `engine`; `jobs.py`
      reads the field. Existing outputs stay where they are (sunset).
    - Every `{tag}` has a visible field on the node, and the node's
      outputs list them in the default template's order, so the user
      sees what each tag expands to while choosing a layout. Saved
      workflows keep their values and links (new inputs are appended;
      deploy migrates any output links whose slot moves).
    - After each run the node shows a read-only summary of every tag's
      resolved value (December 29, user found `character`, `name` and
      `id` invisible on the node: the fields are blank-means-automatic
      overrides and no output is displayed). Override fields stay blank
      by default so one image's values never stick to the next.
  - [x] "Follow running job" in ST Queue and ST Batch (December 29,
    user: build with the engine-field work, on by default, both tabs).
    Implemented December 29 (Harbor; browser check pending a restart):
    the live tab is named `ST Live` and follows only while an ST tab is
    the open one, so it never replaces a workflow being edited; a
    "Show running job" button opens it on demand. The graph comes from
    `/sovereign/running_workflow` (the editor graph the browser queued).
    Today both tabs build every job in one reused tab, so after queueing
    the canvas shows only the last job's graph; ComfyUI shows progress
    and outputs only for nodes of the open graph, so other engines'
    composed jobs show nothing. When a queued job starts, load that
    job's own workflow (carried in its prompt) into a separate
    "ST Queue live" tab so its input image, prefix values, progress,
    outputs and compares show as in a manual run. A checkbox turns it
    off; queueing never uses the live tab. Meanwhile a past job opens
    from ComfyUI's queue/history sidebar or by dragging its output
    image onto the canvas.
    Reworked December 29 (Harbor, live browser check on Sovereign Test):
    ComfyUI sends a job's start, progress and image events only to the
    browser session that queued it, so a second session never followed.
    The user chose to show the last finished job instead: on each
    queue-change `status` event (sent to every session) the newest
    `/history` job is loaded into the existing `ST Live` tab with its
    saved outputs (images, compare, resolved prefix values). The
    follower also starts from ST Jobs, and a reload reuses the open
    `ST Live` tab. A view choice frames each job: **Images and prefix**
    (default, matching the view the user picked: load, save, compare,
    prefix and resolved-values nodes, beside the open sidebar), **Fit
    whole graph**, or the workflow's saved view. **Show last finished**
    and **Show running job** buttons open them on demand.
  - [x] Frame the ST Batch and ST Queue tabs like ST Live
    (December 29, user: lower priority than ST Live): when either tab
    loads a workflow to queue, apply the same view choice (images and
    prefix by default). Built December 30 (`applyView` in
    `queue_common.js`, framed once the loads pause); browser check
    pending a restart.
  - [x] ST Jobs reads like ComfyUI's job history (December 30, user).
    - Next up (the next 5, numbered 5 to 1) now sits above Running, which
      sits above Last finished, so the queue flows down into the finished
      list.
    - Each finished job shows a small thumbnail of its first saved image.
      A click opens it full size; a click or Escape closes it.
    - Built December 30 (`jobs.first_image`, `st_ui.thumbnail` and
      `lightbox`); Python and Node tests pass.
    - Thumbnails need a ComfyUI restart. Until then the light summary
      shows them from ComfyUI's own job list.
  - [x] **P3 ai** *Closed December 30; the remainder moved to
    [SC7](../../2026-12-30-st-comfyui-tools.md#tasks).* Polish the ST tabs so they look finished, not alpha
    (December 30, user: borrow the small things that work in ComfyUI's
    job history, without clutter; simple ones now, complex ones later).
    Candidates:
    - a live preview or progress bar for the running job;
    - coloured result markers;
    - thumbnails in ST Live's and ST Batch's job lists;
    - consistent headers and spacing across the four tabs.
    - Built December 29 (simple ones; effective after each restart): a
      ticking elapsed time and progress bar for the running job in ST
      Jobs (amber once past its expected time), coloured result markers
      in Last finished, and one shared header style (`st_ui.js`
      `title`, `marker`, `progressBar`) for ST Jobs, ST Batch, ST Queue
      and ST Upgrade. Still open: thumbnails in ST Live's and ST Batch's
      job lists; ST Batch and ST Queue laid out centred like the other
      tabs (December 29, user: "not as big a deal as with ST Live").
  - [x] **P2 ai** One home per engine (December 30, user): engines and how
    to tell a workflow's engine are defined once, in `workspaces.json`
    `engines`, so adding one (Mage Flow, Flux and others are planned) is
    an `engines` entry plus its `_templates` file, with no separate
    hard-coded lists.
    - Started December 30: `engines.<engine>.models` (model-name parts)
      is published with the engine choices and drives `graphEngine` in
      `compose.js`.
    - Built December 29 (Harbor): each `engines` entry now also has its
      `label`, and `standard` (Qwen), `folder: false` (Qwen, MiniMax)
      or `video` (MiniMax) where they apply; the schema checks them.
      `source_naming.engine_registry` reads them for the generator
      (`ENGINES`, `ENGINE_FOLDERS`, `STANDARD`), and
      `bin\comfy-nodes.cmd` generates `filename_node/web/engines.js`
      from them for the ST tabs and ST Jobs (`jobs.py` `ENGINE_FOLDERS`
      and `MODEL_ENGINES`, `jobs_view.js`, `batch_queue.js`/`.py`, and
      the standard engine in `compose.js` and ST Upgrade).
      `IMAGE_ENGINES` follows `video`, and the FireRed prompt rules in
      `compose_rules` apply to any engine that configures them. A test
      fails when `engines.js` is out of step with the config. Tests and
      `check.cmd` pass; installed, effective after each restart.
    - Still hard-coded (generator behaviour, not engine identity; fold
      in when it is next changed): `comfy_workflows` MiniMax video
      handling and FireRed's own prompt steps (`engine_prompt`,
      `build_from_master`), the engine sets in `refresh.py`, and
      `naming.py` `QWEN_OUTPUT` (the legacy output pattern).
    - Goal: the engines offered follow the `_templates` provided.
  - [x] ST Jobs improvements (December 29, user; build with the items
    above). Implemented December 29 (Harbor; browser check pending a
    restart), plus countdown badges on ST Queue and ST Batch while they
    queue (user, December 29: "show the batch decrementing as it is
    queueing up larger numbers"). The badges set `iconBadge` on
    ComfyUI's reactive sidebar tab list:
    - A count badge on the ST Jobs sidebar icon, like Job History and
      Assets, showing the real number of queued jobs (running plus
      waiting), taken from ComfyUI's `status` event (`queue_remaining`),
      so it is not limited by the 200-job history cap and shows without
      opening the panel.
    - "Next up" moved to the bottom of the panel, showing the next 5
      waiting jobs (December 30: moved above Running, see ST Jobs reads
      like ComfyUI's job history). In the light summary (a ComfyUI started before the
      `/sovereign/jobs` route was installed; ComfyUI's `/api/jobs` does
      not describe waiting jobs and its `/queue` returns every waiting
      graph, too heavy to poll) the section is shown with "available
      after this ComfyUI restarts" instead of being hidden (December
      29, user could not find "Next up" on Sovereign Test).
    - Refresh when a job finishes, fails or is interrupted, and when the
      queue changes, using ComfyUI's websocket events (the same events
      its own queue and history panels use), with a slow poll kept only
      as a fallback.
  - *Moved December 30 to [SC8](../../2026-12-30-st-comfyui-tools.md#tasks).*
    An "ST Assets"
    panel like ComfyUI's Assets where choosing an output shows the
    image, its source input image and an image compare of the two.
  - [x] Trim pre-generated engine copies (December 29, user decision;
    after the engine field). Only `0_Edit` pre-generates every engine
    (Qwen, Qwen 2.1, Ideogram, SenseNova and FireRed, added there for
    every workspace that uses it), because that is where the user starts
    early, opens all the nodes and saves `_custom` or `_curated`
    versions. Every other stage pre-generates only Qwen (plus MiniMax
    for video); other engines come from queue-time composition and
    their installed copies are retired. Repository counts on December
    29: Qwen 40,402, FireRed 21,703, MiniMax 956, Qwen 2.1, Ideogram
    and SenseNova 45 each.
    - Implemented December 29: `engines.firered.phases` is `edit` and
      `final` (FireRed is the only `final` engine, so its 48 `Final_Look`
      copies stay, as MiniMax stays for video). New `make --prune`,
      passed by `refresh`, deletes generated repository workflows of the
      engines it makes, within its filters, that nothing builds any
      more; deploy then removes their installed copies after a backup.
      Preview: 21,657 FireRed Alpha and Scene copies pruned, 2,001
      FireRed `0_Edit` copies created, no Qwen copy touched. The
      compose parity test now builds its FireRed sample in memory
      (`created_workflow`), keeping Prime face-lock, Signature and fx
      coverage. Applied by the next full refresh.
  - [x] Every deployed ST template is usable as an engine in every
    install (December 29, user, after checking ViperUI). Found: Viper
    UI, Viper VUI and the general ComfyUI install hold the
    `ST2_Qwen21/Ideogram/SenseNova_Edit_V2` templates and offer every
    engine, but `composable_engines` applies `engines.<engine>.workspaces`
    (Sovereign Test), so only FireRed gets compose rules there. That
    limit should govern pre-generated copies only; composition should
    follow the templates deployed in the install, and a new template
    becomes available without code changes.
    - Done (December 29): `composable_engines` no longer applies the
      workspace limit; `deploy --templates` published the new
      `st-engine-choices.json` to every install, and `--mode overwrite`
      replaced the 9 V2 templates per install that still had the
      filename node from before the engine fields (backups under each
      `.sovereign\workflow-backups\20261229-133518-897008`). A template
      for an engine not yet configured comes with the template list.
    - Also fixed: "Show running job" on a ComfyUI started before
      `/sovereign/running_workflow` existed failed with "Unexpected end
      of JSON input" (an empty 404). It now reads the running job from
      ComfyUI's own `/queue`, and a missing ST route reports that a
      restart is needed. Installed; a hard browser refresh picks it up.
  - [x] *Closed December 30: ST Upgrade (NT10) converts the `_`
    workflows, so composing onto older shapes is not needed; its two
    reported gaps (text-to-image, two loaders) moved to
    [PV6](../../2026-12-22-art-workflow-v2-prompts-prototype.md#transfers-from-the-candidate-templates-plan-december-30).*
    Compose from the user's `_curated` and `_custom` workflows
    (December 29, user): when the prompt and image can be read from the
    selected workflow, any engine can be applied to it. Reuse NT10's
    inspect slice for the older shapes (stock 2511 subgraph, flat
    `TextEncodeQwenImageEditPlus`, `CLIPTextEncode`); report, never
    guess, a workflow it cannot read. Decided (December 29, user): outputs
    keep the workflow's own filename node settings. Where parts of its
    prefix follow the standard ST layout, use them and fill `{engine}`
    and `{variant}` for the composed engine. A purely hand-curated prefix
    keeps its own text, but the engine and variant are still injected in
    the normal way, so every output records the engine that made it.
    Built for hand-edited V2 prefix nodes (December 29, `withEngine` in
    `compose.js`; Node tests pass; not yet installed). Reading the older
    `_` shapes remains open.
    - Built (December 30) for Sovereign Test's 47 `_custom` workflows.
      All are V2 with an old 4-field prefix node, a prompt subgraph and
      output names that differ from their workflow names; until now all 47
      were refused. Now:
      - A hand-named workflow's copy is listed as
        `<folder>/<engine>/<name>_<Engine>.json`.
      - Its output keeps its own naming with the engine put in, the
        source's own engine being told from its model.
      - A literal or hand-renamed save prefix gets the engine folder and
        word.
      - Old prefix nodes are padded to today's fields.
      Node tests pass. A browser check on a `_custom` workflow with Qwen
      2.1 is still to do.
    - Every output names its engine (December 30, user: "we should always
      provide an {engine} in the prefix"). A workflow queued as it is whose
      prefix has a blank engine field gets the engine its model runs, so
      the Qwen output of a hand-made workflow lands in a `qwen` folder.
      Generated workflows already set the field.
    - Goal (December 29, user): every `_curated`, `_custom`, `_dynamic`
      or other `_` workflow is eventually upgraded (NT10) to a standard
      template, after which its filenames follow standard ST naming.
      Non-standard workflows remain only while testing new `_raw`
      downloads.
  - [x] Template drop-down in ST Queue and ST Batch (December 29, user):
    keep the standard-set checkboxes, and add a choice of any ST template
    in the install's `_templates`, so V3 templates are usable as they
    arrive. Decided (December 29, user): a multi-select list of any
    templates, used with or instead of the standard checkboxes (the user
    may uncheck all of them and run only the listed templates).
    Stock downloads (for example Viper VUI's `image_*.json`)
    need NT10 conversion to the ST shape before they can be listed.
    Decided (December 29): a version other than V2 becomes part of the
    engine name (`Qwen_V3` gives folder `qwen_v3`, file
    `..._Qwen_V3_...`). Built (December 29, `web/templates.js`, Node
    tests pass, installed; the list was seen in Sovereign Test's ST Queue
    with 10 templates). A queue run from the list awaits the restart.
  - [x] Dynamic engines not rendering (December 29, user): Ideogram,
    SenseNova and Qwen 2.1 jobs failed while pre-generated Qwen and
    FireRed ran. Cause: Sovereign Test's server still ran the old filename
    node, which rejects `{engine}` in the prefix that the new templates
    carry. Fix: restart the install. Added a guard: the tabs check the
    server's node once per page and skip composed jobs with a restart
    message.
    Still failing later on December 29 (user): the Sovereign Test server
    process had run since December 27 and had never loaded the new node;
    it needs a full restart. The composition test was found to depend on
    the stored generated workflows matching the current data/art wording;
    it now builds both sides from the current prompts. from Sovereign Test (December 29, user): the
  - [x] Template node layout from Sovereign Test (December 29, user): the
    user moved nodes in the templates (Qwen KSampler up, MiniMax video
    size). Saved against the old server, the live files had also lost
    the filename node's engine fields and changed some toggles, so only
    node positions, sizes, groups and view were merged into the repo
    templates (checked: no other change), the V2 twins rebuilt and all
    installs redeployed (backups in each install's
    `.sovereign\workflow-backups`). The user confirmed only positions
    were meant to change.
  - Converting `_` workflows to templates in place (generate or update
    rather than queue and discard) is NT10's "Upgrade to the standard
    template", already required before this branch closes.
  - *Moved December 30 to [SC4](../../2026-12-30-st-comfyui-tools.md#tasks).*
    Quicker regeneration for data tweaks (December 29, user; after
    the trim). Deploy already writes only changed workflows, but `make`
    rebuilds everything and deploy compares every workflow in every
    install (the December 29 full refresh took about 2 hours, 52,134
    files, because a shared figure file touches every hero). Rebuild and
    deploy only the workflows whose source data changed.
    - Measured December 29 (the December 29 09:55 refresh log, 7,439 s):
      deploy 4,103 s over 54 scopes, post-check 1,763 s, make 1,256 s,
      prompts 309 s. Deploy time follows what it writes (about 0.1 s per
      changed workflow with its backup: 864 s for 8,234 in Angel
      Primes); a scope with nothing to write still takes 50 to 70 s to
      compare. Stale FireRed Alpha and Scene workflows (21,657, from
      before the engine trim) made up about half of the writes.
    - Not built (December 29; the user: only "if that's not a huge issue
      or risk missing items"): skipping the deploy of scopes `make` left
      unchanged would miss installs left behind by a failed or partial
      deploy, by edits made in an install, or by a home change in
      `workspaces.json`. A safe version needs a durable per-scope
      "deploy pending" record cleared only by a successful deploy and
      check; build it when the regeneration time matters again after
      the FireRed cleanup.
  - *Moved December 30 to [SC1](../../2026-12-30-st-comfyui-tools.md#tasks).*
    Parking (next series, after this branch closes; December 29,
    user): pick chosen source images, not just folders and counts, in
    ST Batch and ST Queue. Review earlier outputs and save chosen
    renders into Inputs, in a subfolder belonging to that image, so a
    later stage uses them as its source. Example: a wardrobe run works
    best from a background-free `0_Edit` render, in a pose or a
    specific image the user likes. Today the user finds these through
    ComfyUI's image selector, which lists generated images, and must
    remember which one was run. This needs a better image selector in
    the ST tabs. Engine roles behind the defaults: Qwen stays the
    pre-selected engine as the fast baseline every engine is compared
    against (its more cartoon-like output also suits quick tests of
    complex scenes). Qwen 2.1 gives better output but is slower.
    Ideogram is fast, but its output and camera angles are too
    inconsistent to be the default.
    - Option a (generate only Qwen copies and compose the others at
      queue time) stays separate and optional.
    - December 29 (user, after ST Upgrade on `9_Heroes`): this cascading
      of generated images into later phases, and saving them into the
      library as they go, is the next major topic.
    - December 29 (user; for V3 and the next branch, with poses as the
      other priority): an image selector opened from the ST tabs, like
      ComfyUI's own image picker with its All Images, Imported and
      Generated views, but able to save a chosen generated image into a
      kept location as a **keeper** (the user's chosen term, December 29,
      for what was first called a "snap"; photography's word for the
      frames worth keeping). Keepers are then picked like inputs,
      without searching through every generated image. Keepers are the
      images that eventually become Shiny or Holo cards, and the early
      keepers (`0_Edit`, `1_Alpha`) matter most because every later
      stage builds on them. The staged tests should also show whether
      SenseNova or Ideogram can serve an "effects" or "polish" stage
      without distorting the person, as they often do now.
    - December 29 (user, after the Fire Dragon five-engine comparison):
      why keepers matter — a card is built by a staged series of
      workflows, each using the engine that is strongest at that step,
      not by one engine doing everything:
      1. Each hero's original photos go through `0_Edit` in that hero's
         own workspace, to remove the background.
      2. In `1_Alpha`, the clothing is adapted or changed to produce
         the Prime and Bare images, with Qwen21 (possibly helped by
         another engine) putting the character in armour while keeping
         her likeness.
      3. That keeper is the input to a scene such as Fire
         Dragon.
      4. A finishing pass (for example SenseNova) may then add flair
         and effects while leaving the person alone, since SenseNova
         tends to change the face and figure.

      More notes:
      - Plain Qwen output can serve game art or smaller, more card-like
        pieces.
      - Every engine stays available for every stage, without
        pre-generating every engine for everything.
      - The user will trim prompt "commentary" so each step does only
        its job.
      - Prompt-tuning observations from the user for the lower stages
        (`0_Edit`, `1_Alpha`):
        - FireRed often changes hair.
        - Hands sometimes go missing or end up hidden behind the back,
          probably because of the "remove objects from hands" wording.
          Some Sisters and Angels originals need that wording.
        - Background removal or expansion happens on some runs and not
          others.
        - Results vary between runs of the same workflow, so judge each
          engine and pick keepers as the best of several runs, not from a
          single image.
        - SenseNova does poorly on these lower-stage edits; the user sees
          it as an effects engine for finished scenes.
        - Ideogram gives odd camera angles but suits some "more
          realistic" poses.
        - In the user's experience, Qwen21 is the most consistent at
          keeping the original (likeness and pose) when removing the
          background and adapting clothing, though not always. Any
          engine can produce a good image now and then. The chain test
          should measure this consistency rather than assume it.
        - Plain Qwen is the fast, generally reliable engine for early
          prompt testing, but its output is well below Qwen21's. It may
          eventually be retired if needed.
        - FireRed is the user's next favourite for backgrounds, but when
          a prompt asks it to do too much it misses many aspects. It has
          its own best uses and stages.
        - Reducing to a bathing suit (Bare) can leave parts of the suit
          showing through later armour (for example celestial armour).
          So the Bare input feeds clothing bleed into later stages, and
          the input image, prompt and engine have to be chosen together
          for each stage.
      - Open `1_Alpha` questions (December 29, user; test after the
        first chain reaches a scene):
        - Which pose or poses suit `1_Alpha`: the straight-on pose does
          not show the body and figure well, so either adjust its prompt
          or prefer the three-quarter (`3Q*`) poses. There are too many
          `1_Alpha` workflows to generate them all; tests pick the base
          `1_Prime` and `2_Bare` flows and perhaps a `3Q` pose.
        - Which `1_Alpha` images carry best into clothing and armour.
          Celestial armour is key: it should look painted onto a bare
          figure, not like a bikini.
        - Whether a scene redefines the armour or gown when given a much
          cleaner input image; later, the staged scenes that only say
          "use what exists".
      - Chained flows (much later; name to be decided): queue a series
        of workflows where each stage takes some or all of the previous
        stage's outputs (or its keepers) as inputs, instead of
        hand-picking images between stages. The Drakness chain test
        (`0_Edit` â†’ `1_Alpha` â†’ `4_Wardrobe` â†’ `5_Scenes`, scored per
        stage) is the first manual run of that idea. The user will run
        this kind of chain for every hero, so a repeatable, mostly
        automated chain is the goal. Tonight's test is exploratory and
        will be re-run in full once the chain is automated.
        - Keeper selection per chain run (December 29, user): a run
          setting with three options.
          - Auto-pick: the most useful, if reliable. For example, face
            similarity to the source photo, using the existing likeness
            face embeddings (`tools/art/likeness_library`), plus checks
            for missing hands or a changed background.
          - Run everything through: no picking; with 2 or 3 runs per
            stage, every output feeds the next stage.
          - Hand-pick: interactive, when the user has dedicated time.
          Start simple: no pausing for hand-picks. Auto-pick needs
          measurement before it can be trusted.
          - First measurement (December 29, scratch, stages 1–2): face
            similarity to the traced source photo (followed through the
            keepers' saved prompts) ranged 0.50–1.00. It did not agree
            with the visual picks on its own: an Ideogram edit that
            barely changed the photo scored highest. Repeat runs of the
            same engine and pose differed by up to 0.1. So face
            similarity can reject failures (wrong or distorted face) but
            cannot pick a keeper alone. Auto-pick also needs an "edit
            happened" check (background or outfit changed) and
            missing-hands and leftover-clothing checks.
          - Stage 2 (`1_Alpha`, 48 jobs, December 29): Qwen21 was the
            most consistent across runs and kept the hairstyle (the
            selfie's bun). Plain Qwen let the bun down (face similarity
            0.60–0.68 caught that) but is the only engine whose `3QG`
            pose actually turns the body; Qwen21's and FireRed's `3QG`
            stay nearly front-on. No hands went missing at this stage.
            The face score mostly agreed with the visual picks here.
            One false second-face detection scored âˆ’0.10, so scoring
            should use the most confident face, not the largest.
            Keepers: Qwen21 Prime, Qwen21 Bare, and plain Qwen Bare
            `3QG` (padded to 1248x1664), all from the garden photo.
          - Prompts were tuned for plain Qwen (December 29, user).
            Qwen21 should turn the body too, so the `3QG` wording needs
            revisiting for Qwen21 and the other engines. Likely causes:
            the view `data/art/studio/views/body/three-quarter-studio.json`
            only asks for "turned slightly toward the camera", while
            the same set also asks for a barefoot A-pose
            (`barefoot-a-pose.json`) and frontal lighting. Qwen21
            follows the reference image's front-on stance more closely
            than plain Qwen does. The user's decision is needed before
            any wording change, since the data is hand-curated.
            The user chose a scratch test: a copy of the workflow with
            firmer turn wording, on Qwen21, 3 runs, with no data change.
            Result (December 29, 6 jobs from the Qwen21 Prime `3QG`
            prompt):
            - TurnA, a firmer turn sentence ("whole body – feet, hips
              and shoulders – rotated about 45 degrees to her left,
              away from the camera … head turns back toward the
              camera"), gave a partial turn.
            - TurnB, which also replaced the wearing line's "toes
              pointing forward" with "toes angled the same way as her
              turned hips", gave a clear three-quarter turn in all
              3 runs, with likeness kept.
            Two cues held Qwen21 front-on: the weak view sentence and
            the outfit's forward-facing feet. Candidate data change
            (user decision): firm up `three-quarter-studio.json`. Feet
            direction belongs in the pose, not in the wardrobe text.
            This argues for injected poses that own the feet wording.
            Sheet: `tmp\chain\s2\turn_test.jpg` (scratch).
          - Kept Qwen21 renders were named `Unknown_...` in stage 3
            (fixed December 29). The trace only recognised plain Qwen
            and FireRed names ending in `_`. Qwen21 saves without the
            trailing underscore, so the walk back to the photo stopped
            at the keeper. Generated names now match every engine in the
            shipped `web/engines.js` (from `workflows/workspaces.json`),
            with an optional trailing `_`. Test: `test_naming.py`.
            Installed; effective after a ComfyUI restart. The Curated
            Raven Stance workflow saves under a fixed prefix
            (`_custom/Drakness/Curated/...`), so its outputs are told
            apart only by their metadata.
          - Prompt wording for Qwen21 (December 29, user): the existing
            `data/art` wording was tuned for plain Qwen, and Qwen21 is now
            the target engine. Changing that wording is approved once a
            cue is shown to trouble Qwen21. A later analysis should trim
            prompts that grew long only to steer plain Qwen.
            - First change: the TurnB wording went into
              `studio/views/body/three-quarter-studio.json` (used by
              196 sets) and `barefoot-a-pose.json` ("toes pointing the
              same way as the hips"). 3QG is this grounded view, which
              turns slightly. 3QR (`relaxed-three-quarter.json`) is
              the relaxed view: about 45 degrees with a hand on the hip.
              Regenerated for Sovereign Test only (user, December 29):
              prompts and workflows for `sovereign-test` and
              `sovereign-females` (244 each), deployed to Sovereign Test
              (488 updated). The other workspaces refresh later with the
              user's pending `data/art` changes. Sovereign Test stays the
              mix-and-match observation bed; the real chain testing
              happens later in each hero's workspace (Drakness, then
              other Angels and Sisters). Verification batch
              `a480a21be804` (Prime front and 3QG on Qwen and Qwen21,
              garden keeper, 2 runs each): Qwen21 3QG now gives a clear
              three-quarter turn in both runs, barefoot. Front Primes on
              both engines are unchanged, facing forward and barefoot.
              Plain Qwen 3QG also turns but added black heels in both
              runs, probably from "feet balanced for the selected
              footwear" with no footwear cue. To watch in the trimming
              pass. Sheet: `tmp\chain\s6\sheet.jpg` (scratch).
            - Carry-over observed: hair colouring from earlier stages
              shows up in later images. Scenes also re-describe armour
              (for example Fire Dragon's) that differs from the Raven
              keeper.
          - Scene roles (December 29, user):
            - Ordinary scenes were built to start from an original,
              bare or prime image and create the whole scene, outfit
              included.
            - "Staged" scenes came later, as a pass that pushes effects
              onto an image that already has its scene. Ideally a staged
              pass adds effects to the existing armour rather than
              describing it again.
            - Drakness's scenes are necromancer scenes. Fire Dragon is
              Draknora's (`_originals/9_Heroes/Draknora_*_Fire_Dragon`),
              so it pushes fire colours over her. Sovereign Test prompts
              lack the hero palette; her own workflows include it
              ("Palette: Midnight Violet dominant ... amethyst"). Her
              hero scenes are `_originals/9_Heroes/Drakness_*_{Elegant,
              Elegant_2,Translucent}` (Qwen, Qwen21, FireRed).
          - Stage 4 result (batch `6c026e9f5725`, 20 jobs, on the two
            Raven keepers):
            - Fire Dragon on all three engines turned her outfit red and
              gold. Qwen21 restyled the armour the most. The best face
              score was 0.77.
            - Signature (Qwen) gave her a purple necromancer graveyard
              and kept the Raven armour. It is the best Drakness fit
              (0.73).
            - Staged_Eclipse (Qwen) kept the outfit and pose exactly but
              left the grey studio, adding only amethyst mist, despite
              the template's `Environment:` line (0.52–0.66). The
              template's opening "preserve ... exactly" wins over the
              environment on a studio input.
            - Order to test: a scene first, then a staged effects pass.
              Batch `8442d59d23e6` (18 jobs) runs the three Drakness
              hero scenes on the Raven keepers.
            - Sheet: `tmp\chain\s4\sheet.jpg` (scratch).
          - Drakness hero scenes (batch `8442d59d23e6`, 18 jobs, Elegant,
            Elegant_2 and Translucent on the two Raven keepers): every
            engine gave purple necromancer staffs, smoke and amethyst
            glow, so her own palette carries the colours.
            - FireRed kept the Raven armour most faithfully (face up to
              0.77), but Elegant_2 left one render on the grey studio.
            - Qwen21 kept the armour and added dark arches and smoke
              (0.66–0.74). Kept: Qwen21 Translucent on the Raven keeper,
              in `Keepers\5_Scenes\`.
            - Plain Qwen restyled the outfit most (gowns, swirl
              backdrops) and scored lowest (0.63–0.69).
            - Sheet: `tmp\chain\s4b\sheet.jpg` (scratch).
          - Staged pass on a scene (batch `4fa675ece579`, Staged_Eclipse
            on the kept Signature scene): it kept the graveyard, armour
            and pose and added the eclipse sun and mist. A staged scene
            works as an effects pass once a scene exists, confirming
            the scene-then-staged order. Sheet: `tmp\chain\s5\sheet.jpg`.
        - ST Chain sidebar (December 29, user vision, later phase): once
          testing shows which workflows and engines suit each stage, a
          chain runs only those by default, like pre-ticked batch
          checkboxes. In interactive use the user can tick others to
          test them. The sidebar offers preconfigured chains the heroes
          need, a custom chain builder, and a choice of existing
          keepers (hand-picked or auto-picked) as a chain's starting
          inputs. Design waits for the chain test's engine-per-stage
          results.
          - A chain can start at any stage (December 29, user). A solid
            `1_Prime` or `2_Bare` keeper can be reused for good, with
            only later stages varied:
            - hair changes in `2_Studies`;
            - pose changes or try-ons in `3_Layers`, for example
              motion with hair flying, or a blowing kiss posed before
              the armour goes on (or after; the order is open).
            - The goal is that the image reaching a scene already has
              the hero, outfit and pose right, so the scene stage only
              handles background and effects. Open question: is the
              stage order (pose before or after wardrobe) right? The
              chain test should compare both orders.
          - The existing workflow selection in the batch tabs was the
            start of this (December 29, user). Chains extend it so the
            user no longer walks images up and down the stages by hand.
      - Keeper storage (December 29, user decisions):
        - Location: inside the workspace's input folder, under the
          person, as if uploaded by hand:
          `ComfyUI-Inputs\<workspace>\<Category>\<Person>\Keepers\<stage>\`.
          Not a separate root: ComfyUI reads one input folder per
          install. The batch tabs, the picker and the `{category}`,
          `{character}` and `{name}` tags then work unchanged.
        - Copy unchanged: keep the generated filename and its PNG
          metadata (no resize or rename), so the ST loader still traces
          the original photo and the name keeps the engine and stage.
          Metadata is required, since image-to-image traceability is the
          point (user, December 29). An output not at the workspace's
          standard size (plain Qwen's 880x1184) is scaled and padded to
          it, keeping its name and with its PNG text (`prompt`,
          `workflow`) carried over.
        - Open: keeping should be an explicit choice, not clutter. A run
          may keep its outputs (a `--keep`-style option or a UI
          checkbox) or not (just experimenting). A chain could load
          un-kept generated images directly from the output folder
          (ComfyUI's `name.png [output]` form) and copy only the good
          ones as keepers. Still to decide: how to "pick" a keeper
          inside this process, and whether a person-folder batch skips
          `Keepers` unless it is chosen.
        - The loader lists category subfolder images (December 29)
          because ComfyUI's pre-run check flagged batch selections such
          as `Sisters/Drakness/Keepers/...` as "Missing Inputs" (the
          jobs themselves ran). Installed; takes effect after a ComfyUI
          restart. Test: `test_naming.py`.
      - Prompts currently rebuild everything; the earlier "staged
        scenes" work was the start of testing this staged flow.
      - The observed engine strengths (five engines, two reference
        photos each) were visual judgements, not measured scores:
        Qwen21 kept likeness best; SenseNova had the strongest dragon
        and effects but beautified the face; Qwen21, FireRed and
        Ideogram let the reference outfit, scenery or padding leak
        through; and plain Qwen gave the best illustrated look but the
        weakest likeness.
  - [x] ST Jobs names hand-made and upgraded jobs (December 29, user).
    Their Custom prefix has no stage, so ST Jobs showed `?`. The stage
    now falls back to the template's literal file-name words
    (`{name}_{Engine}_Elegant_2_{id}` gives `Elegant_2`), then its
    literal folders. Covered by `test_batch_queue.py` and checked
    against the live queue (no `?` left); installed, effective after
    each ComfyUI restart.
  - [x] Design and analysis documents (December 30, user: the knowledge
    from this work belongs in designs, not only in this plan). Written:
    [ST ComfyUI panels](../../../design/st-comfyui-panels.md) (as built),
    [ST chain](../../../design/st-chain.md) (proposed),
    [art prompts and engines](../../../design/art-prompt-engines.md)
    (direction) and the [art engine trials](../../../analysis/art-engines/README.md)
    with the [Drakness chain report](../../../analysis/art-engines/2026-12-29-drakness-chain.md)
    and timings. The [runner skeleton](../../../design/comfyui-workflow-runner.md)
    now records that it was realized as the CLI plus the sidebars. The
    chain and staged-scene notes above remain the history; the designs
    are the current description.
  - *Moved December 30 to
    [PV2](../../2026-12-22-art-workflow-v2-prompts-prototype.md#transfers-from-the-candidate-templates-plan-december-30).*
    Qwen21 prompt trimming analysis (December 30, user): find cues
    in the KEY workflows that were added only to steer plain Qwen and
    that Qwen21 follows too literally, then trim them one proven cue at
    a time. Direction:
    [art prompts and engines](../../../design/art-prompt-engines.md#direction).
  - *Moved to PV3.* Bare-feet cue (December 30, user): bare feet come out on tiptoe,
    which looks better than flat feet, but by accident. Add a deliberate
    cue, especially in the KEY workflows, after a scratch test on Qwen21
    and Qwen.
  - *Moved to PV4.* Hide workflows from generation but keep them (December 30, user):
    a data or config switch so weaker workflows stop being generated
    while staying in the sources to bring back.
  - *Moved to [SC3](../../2026-12-30-st-comfyui-tools.md#tasks).* Persistent job timings (December 30, user): ComfyUI forgets its
    job history on restart, so ST Jobs loses every timing. Log each
    finished job (engine, stage, workflow, input, output, start, end,
    outcome, size) under the install's `.sovereign\` folder for ST Jobs
    and the engine trials. Design note:
    [ST ComfyUI panels](../../../design/st-comfyui-panels.md#next).
  - *Moved to SC10.* Parking (later, user: "not get distracted by it right at the
    moment"): test plain Qwen without turbo (no 4-step Lightning LoRA,
    20–40 steps) against Qwen21 for quality and time.

## Branch close (December 30)

The user reviewed every open item (December 30): most moved to the
[V2 prompts prototype plan](../../2026-12-22-art-workflow-v2-prompts-prototype.md#transfers-from-the-candidate-templates-plan-december-30)
(PV1 to PV6, poses first) or the
[ST ComfyUI tools plan](../../2026-12-30-st-comfyui-tools.md) (SC1 to SC10).
A read-only `comfy-nodes.cmd` preview (December 30) found the filename
node and its ST tabs current in all 11 `"v2"` installs, the Viper installs
and plain ComfyUI included. Sovereign Dawn Series (active, not `"v2"`) had
none; at the user's request ("I do want the custom panels deployed to all
workspaces") they were installed with
`comfy-nodes.cmd -w "Sovereign Dawn Series" --apply` (23 files) and
re-checked current. Each install loads them after a restart. What still
gates the branch:

- [x] **P1 ai+you** BC1 Workspace consistency (December 30, user: "We're
  leaving the workspaces in an inconsistent spot"): after the user's
  pending `data/art` edits land, refresh every workspace in one pass
  (prompts, `make --rebuild` of the other groups' layouts, deploy
  including the pending Sovereign Males refreshes), then a read-only
  check that no workspace has pending changes. Moved back from SC9
  (NT9d, NT9e).
  - Done (December 30, overnight, on the user's "automatic"):
    - `refresh.cmd` (run `20261230-010100-305367`, 1,816 s, every phase
      exit 0) regenerated the prompts and workflows that still lacked
      the committed barefoot wording ("toes pointing the same way as the
      hips", `51e50c2378`): 2,685 Angel Primes, 2,413 Drakn Sisters,
      30 Drakn Bound and 3 Sovereign Males files. Its deploy updated the
      3 pending Sovereign Males prompts (NT9e) and 244 each in Viper UI
      and Viper VUI.
    - NT9d: `make --rebuild` rebuilt 40,445 Qwen and FireRed and 956
      MiniMax repository workflows (inputs kept). A plain deploy leaves
      layouts alone, so `deploy --mode rebuild --all --apply` pushed
      them: 47,740 changes in 12 workspaces, each backed up first (run
      `20261230-020149-592813`); hand-made `_custom` files untouched.
    - `pull` saved the 4 changed Sovereign Test `Curated/0_Edit/
      0b_Background` workflows (the user's December 29 edits) and the
      new ComfyUI `qwen21/qwen21_0b_Background_Pose.json`.
    - Read-only checks: `status.cmd --check` exit 0 (every active
      workspace 0 stale, 0 missing, 0 install-only; no generated
      duplicates); `sync-inputs.cmd` preview 0 not found in all 12.
      `status --check` used to fail on the planned, uninstalled Elder
      Dragons; it now reports a missing install as a failure only for
      an active workspace (test
      `test_check_fails_on_a_missing_install_only_when_the_workspace_is_active`).
- [x] **P1 you** BC2 Restart ComfyUI and both Viper installs, then the live
  checks pending a restart (NT11's real queue run and the full ST Jobs
  route; NT12's composed jobs and a `_custom` workflow on Qwen 2.1; the
  framed ST Batch and ST Queue and "Follow running job"; NT8c and NT8e
  below).
  - Fixed (December 30, user: "I tested with open workflow and it previews
    but won't queue"): ST Queue's Queue button copied the open workflow
    with `structuredClone`, which throws `DataCloneError` on ComfyUI's
    reactive workflow state (confirmed on the live Sovereign Test page), and
    the error was swallowed. It now copies through JSON (`plainCopy` in
    `single_queue.js`, test in `single_queue.test.mjs`) and shows any copy
    error in the summary; installed with `comfy-nodes.cmd --apply` (11
    installs). Retest after a hard refresh is part of BC2.
  - Done (December 30, user: "I have completed BC2 in sovereign test, and
    all things look good other than the few we discussed and I did verify
    the open folder fix"). The remaining issues discussed are already
    owned by the V3 plans (PV1 to PV6, SC1 to SC11). The Celestial
    workflow the user edited while testing
    (`Female_Qwen_Showcase_Celestial_Skin_Ascended.json`, the only stale
    file) was reset from the repository with `deploy.cmd --group
    sovereign-females -w "Sovereign Test" --match Celestial_Skin_Ascended
    --mode overwrite` (backup `20261230-094845-643174`); Sovereign Test
    then reported 3,393 aligned, 0 stale.
- BC3 (done December 30): NT8c, NT8d and NT8e confirmed in use (their own
  boxes above); NT8c and NT8e in the BC2 live checks.
- BC4 (done December 30): the older workspaces' missing chosen images
  (under NT12).
- [x] **P1 either** BC5 Last step before the merge: Beacon's final review of
  all open plans and documents, archiving what is complete by the
  [archive guide](../../../guidelines/ARCHIVE-GUIDE.md) (December 30, user;
  asked as Q-9ef732fda074-6 in the
  [Harbor and Beacon thread](../../../collab/2026-12-22-harbor-beacon-sync/README.md)).
  - Done December 30 (Beacon). With the user's choices: NT11 and NT12
    closed on the BC2 evidence and this plan archived (see
    [Result](#result)); BS8c9 moved to the art open topics; STATUS
    refreshed; the long-open collaboration questions noted for Harbor.
    The answer below Q-9ef732fda074-6 lists what changed and what was
    left for the user.

## Source (verbatim)

<!-- markdownlint-disable MD013 -->

``````text
Also, while you wait - I think we now have the latest STx_ templates with the custom nodes built into them so wondering if we can put together some the additional STx_xxxx_V2 templates based on the ones we want to test as candidates so when I test I can either use the raw ones in my ComfyUI workspace or we can get ready to deploy our custom versions to Sovereign Test as a place to validate a curated version for the Female 0_Edit series in that location.  I think the generation process is setup to define additional templates for different stages or areas - like I can get Qwen and FireRed in some later series and based on what we want to test - wondering if we can't figure out how to leverage the 0_Edit series (in some capacity) for a test.  At a minimum, getting the proper STx_ templates setup is priority.  Then figuring out how to get something ready what can test our generated prompts would be second and I don't need a ton of duplicates in every 0_Edit ... but a sampling of them - including the Custom versions would be useful.  So you can do research and ask me questions for formalize the plans while we wait.  You will be in charge of bringing in and testing the new templates.
``````

``````text
Beacon will work on the next phase or prompts while you work on new models/templates to test them with.  That's the shared next phase - which will be in a new branch - what we're doing is preliminary since Beacon is still working on getting verything converted to V2 across the board.
``````

Answers to Harbor's questions (December 22):

``````text
plan_home=new-plan, candidates=Ideogram 4.6 (ready now), Qwen Image 2.1 (7.9 GB download; revive archived ST1_Qwen_B_Pose), Qwen 2.1 Turbo (17.4 GB), SenseNova U1.6 with turbo switch (27 GB), Qwen 2511 action LoRA, I picked the top 5 - we can add the remaining ones as optional, unless you feel like any of them have more of a chance to run efficiently and should be also included.  I do want to limit scope of just how many models I need to download, but also want to make sure I don't skip something that has high potential., template_scope=It is fine if the new STx_xxxx_V2 templates do deploy everywhere as a small number of files, but I only want the ones with the full generated prompts to be in Sovereign Test for the Female and 0_Edit series as appropriate.  If that can work out without a major coding change.  Small coding change sure, but not a major one since that is potential for collisions if it's not just config related., sampling=engine, sample_size=wider, notes=I am fine with the Ideogram License as I won't be making $1M if I make anything at all.  But we can test it regardless and deal with license if somehow I pick it and I become rich and famous.
``````

December 24 (user):

``````text
Let's commit these and push - and then let's go ahead with making the qwen21, ideo and nova versions for 0_Edit and let's just make them for the Female and do the entire 0_Edit series for each.  That'll be my place to test how existing prompts work with each in that series that exercises most of the things I would want to test with each.  Once you get that added, we can generate and deploy them to Sovereign Test only.  We can deploy the FireRed everywhere as well.
``````

``````text
There is also one additional thing to add to the templates is that I noticed that the newer Qwen template allows for image size selection and that the default when it takes a 944x1104 produces a different size than 944x1104 - and I also did testing to produce 1248x1644 within that Qwen21 and the output for the 0_Edit is much higher quality than 944x1104 ... so we need to step back and re-assess what the right size is for both likeness to produce as the initial images and what size is truly best for the various phases to produce along the way.
``````

``````text
I would like to know what is the right size to be using with the intention that I am creating cards that will be displayed most on mobile devices or tables in our game.  Both in landscape mode (where we'll have them be on one side of the screen and stats and other items on the other side)  in portrait mode it'll just be the card on top and whatever space is below we use or maybe it fills the entire screen.  That's some of the understanding of best practices I need included in the decision so we don't oversize our images too early - but I also found that having lower quality images was producing lesser quality scenes as well.  So the more detail early on, it carries into a complex scene - lower quality of the entire head to toe was not rending as good when upclose images were taken compared to larger early images for scenes that might capture someone crouched or not standing.  So ultimately I need to figure out what standard or standards to be using.
``````

``````text
I am fine if we need to go back to the likeness and rebuild of a universe with proper size.  The early analysis was fragmented and we landed on the 944x1104 based on some factors and how Qwen was sizing them to that size from our originals - so we just cropped and padded to get there - but if we need to scale up originals that's also fine in the likeness - whatever really makes the most sense on what the proper size should be based on what we've learned now.  So you can put in recommendations into the .md file and we can think about where to start and if that means back at regenerating the universes with a new size, that's fine.
``````

``````text
Let's go ahead with making changes to the engine to generate the other sizes and we can run a small universe like duvals or most wanted for some tests.  I am also considering if we should remove the head and chest crops as I am not using them a not sure if those actually work the best or not.  If we use some for thumbnails and such we can keep for now since space isn't a huge issues until we can decide.  It would also be nice if likeness could also determine if the image that's scaled or cropped or padded is a good candidate for using and not just the likeness score - I know that's more complicated, but probably needs to be considered if we go down this path of the engine changes.
``````

``````text
If I do keep this size and want to keep head crops we need a solution that does still produce the cropped versions - as long as they are actually usable
``````

``````text
also - we might as well run the sovereign females overnight so that one is in place for tomorrow morning when I get up and I can test how those images work on a variety of workflows with all the workflows - even the older qwen so I can judge a compare
``````

December 25 (user):

``````text
Let's do the two fixes so that we get things cleaned up - so we can remove those small versions and let's also make the screen be more generic and say something else than the size.  I'd also like some help in looking at the photos that we do have deployed to sovereign females that are 944x1104 and to deploy the new sizes in sovereign test.  We can drop the existing ones directly into the sovereign test as that's not what we want anyway.  Can you with those items.
``````

``````text
I guess that's why I am looking to the newer Qwen21 template as the standard Qwen and the others Firered, Ideogram and SenseNova would be for special cases - at least that is my initial observations - so I can keep the existing Qwen ones as a baseline and just compare - but ultimately, I think we'll sunset those in favor of Qwen21 - which I think we'll just call it Qwen and _V3 for the suffix.  Just to keep the name simpler - but that's what will come after testing.  The only reason I'd stick with existing one is that 2511 is better than 21 - but that's not my initial reaction.
``````

``````text
Is is possible to also regenerate all the workflows to include the few edits I did for Sovereign Test or will that then cause issues with the images and other things we just did?  Sorry, I should have asked for that first since those few changes matter for some templates I want to test with.
``````

``````text
While we're at it - the 4-5 images I am using are the additional workflow candidates I would like to have always deployed in to the respective angels, sisters, models folders as part of the testing I am doing - this was something I wanted to expand on with the selected workflow images as a set and not just a single one.  We do have the main one that get's copied to the root of inputs for simplicity, but I'd also like to add these additional images for each of the identities into the workspaces - including the Models which should deploy into Sovereign Test and Sovereign Females - basically in Sovereign Test it's all the angels, sisters and models along with selected images for the workflows into the root.  In Sovereign Females, it's the same (at this point) and the other Angel Primes, Drakn Sisters, Drakness should get their respective ones.  I'm also thinking that for selected workflow images.  I'm to a point where the new image size is likely going to prevail, so what does it take to get those things recorded into the workspaces .json so that when the code that deploys the Inputs would always do both the main selected workflow and the additional workflow images I am choosing to work with?
``````

``````text
Catalina comes from the People universe - not the sovfem
``````

``````text
It's still the older one as we haven't re-generated People with the new sizes - that's still necessary to happen at some point.
``````

``````text
Is this a rock-solid approach we're taking or are we fragmenting the code - just want to make sure that we have a solid plan to transition to the new sizes while retaining the ability to revert things back to smaller sizes.  Basically the entire process needs to be able to support with sizing based on configuration and how things are working.
``````

``````text
Deploy the 34 prompts to females and test.  Also rebuild the People universe.  We can tackle other decisions after.
``````

``````text
I was also thinking that each workspace could have it's own size setting - so that the standard size would be used if it wasn't set to 944x1104 at a specific workspace.  Each universe is also built with a specific size, and that can be global setting since universe isn't tied to a workspace, - but a workspace needs to be tied to a universe that matches it's sizes.
``````

``````text
The Qwen21 template seems to be producing an image with a odd nature background when I use it - I tried to modify the prompts and delete images into the subgraph, but something is causing it to be odd compared to how the standard template we were using was working that we started with.
``````

``````text
Background_Pose works - but the regular background one doesn't seem to work
``````

``````text
I've never see that with denoise like that before - making up a background that didn't exist - that's a bit concerning as sometimes I do want denoise to be set, but this is odd and will need more effort - I also need to re-position things in the templates so that the generated ones save the positions so that fields are more aligned to how they are placed in the existing qwen v2 templates - if you can try to do that as well for all V3 templates
``````

``````text
The compare images doesn't seem to be right for the qwen compared to the ideo workflows when in batch/queue mode.  Qwen 21 seems to show the initial image selected and doesn't represent the batch one that was in the run.  Ideo seems to work right as each one is processed in those batches.  Not sure about nova.
``````

``````text
a) The denoise did fix the initial issue with the background, but I need to test more with denoise settings as it seems odd since I had used denoise .90 and .95 in other places and it did not invent odd backgrounds.  b) The reorg of the nodes in the workflows was better, but not exactly right ... so I did adjust a few of the templates directly.
``````

``````text
Actually - if those workflows are already existing in Sovereign Test and Sovereign Females, then I'd want to regen, but I guess I want to make sure that those two workspaces are up to date fully
``````

``````text
Let's rebuild the a) people universe - also add the remaining items to the open tasks for the work we're doing
``````

``````text
One other thing to add - I have a lot of older _custom workflows done prior to our custom nodes that I would like to be able to convert to a series of qwen21, ideo and nova - basically just taking the prompts out of them and selected image and building an entirely new set of workflows.  I'd actually like that as a GUI where I could point to an install - either in ComfyUI or ViperUI or whereever directory using some selector and choose a sub-director or all or whatever and then to select which workflow templates to use to "upgrade/convert" any older ones to - no matter whether they were firered, qwen original, qwen edit v2 or what they would be.  Along with that - I'd also like the GUI to be able to allow me to inspect the existing workflows in an install and if that workspace is active and running be able to launch a batch similar to how we queue batches for a workflow based on Angels, Models, etc... but also to be able to pick from the workflows in that workspace to queue up.  So in theory, for Sovereign Test the gui could select Models and 0_Edit/0b_Background for 4 images and choose qwen, qwen21, nova, ideo in this case and it would then queue the entire series up. That might be too many at once, but that's the concept where I don't need to queue each workflow by hand, and the GUI just reads the install directory to see what exists and reads inputs to see what image to pick from.  Both make sense to ideate on and add to the upcoming work?
``````

``````text
What would it take to build the CLI's and a sample GUI that interacts with them for me to test with?  IT would be fairly beneficial in current state - not critical, but it's an interesting thing I would use for sure in my ViperUI that is not part of the Sovereign Territories universe - but would allow me to upgrade and convert a lot of my items.  That would also include video and other workflows - basically, take any older existing workflow no matter what initial template was used and specify which variations to convert to and specify the location where to write them to.  I also want to review how the subdirectory structure is aligned as well - but for now we'd follow the existing patterns where things are in subdirectories based on the template and the originals are still qwen v2 ... until we get to V3, then we'll likely adjust.
``````

Answers (December 27): start=record-next-branch, home=repo

``````text
I have a bunch of workflows showing up under B:\Comfy-Desktop\ComfyUI-Outputs\Sovereign Test\sovereign-females\Unsorted\victorya_vale\0_Edit\background\qwen21\Custom and that's intresting as nobody should show unsorted - so some issure
``````

``````text
Seems like the enhanced one is always Victoria Vayle
``````

``````text
This is why I think I need my own GUI or an App or something in comfyui to make sure I can generate large batches across multiple workflows for models, angels and sisters and queue them up properly.   Maybe I made a mistake or the queueing we have isint quite rithe.
``````

Answer (December 27): remove the queued Victorya jobs.

``````text
We need the fix and to clean-up all th evictorya photos that are extra.  I probably need to start the entire 0_Edit/0_Background all over and clean everything up to start fresh
``````

Answers (December 27): outputs=all, queue=clear

``````text
Ultimately what I wanted to do was queue up all the qwen 21 for all models, angels and sisters for the entire 0_Edit/0_Background - the other option was to queue Models for the entire 0_Edit and all phases below.  That's why I want the CLI and GUI or app in ComfyUI to make that happen.
``````

``````text
yes - ViperUI is my experimental workspaces where I have copied older workflows from somewhere in ST workspaces and also a bunch of hand-curated versions that are not safe to put into gitlab - hence it's own independent directory, so it's a hybrid workspace and the new tabs should be more general and support that install of where inputs, outputs and workflows are defined.  I don't have all the latest ST templates there and most of my hand-curated are some variation of older versions and my goal for viper ui is that any of my hand-curated prompts could be injected into a Qwen, Qwen 21, FireRed, Ideo or any other ST engines templates we have setup without having to have copies of those for each locally.  I'm not sure if that's how the ST batch is working already and whether or not that can actually start to save on the number of pre-generated workflows if we stick with the Qwen as default (for now) and support all other engines more dynamically in ComfyUI.  More thoughts, but want to be clear on what the final outcome might look like.  If the short term does require all pre-generated versions - that's where the conversion aspect came from.  Right now ViperUI workspace install for workflows is a hodge-podge of things and my goal is to get all the ST workspaces and Viper workspaces in sync and using these custom nodes, tabs and standard ST templates.  ViperUI is a multi-purpose workspace and yes, some NSFW items I write there - so be careful not to read all the prompts or put any of them into our repo.  Just making sure we're clear on what the Viper installs are for.
``````

Answers (December 28): record=yes with a twist, threshold=more than 500 jobs or more than 8 hours estimated

``````text
Yes, record it with a slight twist - if there are pre-generated versions of the workflows, we'd use them directly ... but if they don't exist then we follow them.  We'll need a workspaces.json config that can indicate if we do or don't pre-generate the workflows in stages.  We do need to prove first that we can support the dynamic generation and then we can consider whether or not we do pre-generate all engines or it's much more dynamic.  What that may also mean is we need another ST Queue - either as a tab or the custom node which could support the same engine selection if I have any workflow I am hand-editing.  Basically the ST Batch is good for entire stages, but if we go with dynamic and if we only have the prompts in a single workflow - I'd still like to specify which engines to run it for.
``````

``````text
We're actually working a bit deeper on how things will work - but if we can stop the pre-generation of all the engine variations and it's easy for me to specify which engines to use for a single workflow or in the batches (like we're doing) then I do believe we can stop all the pre-generation of workflows and maybe have more config locally in the workspaces that can even "pre-select" the type of engine that is preferred - like where we offer FireRed in some cases but not all.
``````

``````text
I guess what I am saying is that the two Viper workspaces can be supported for pushes of templates, copies of Female (like in Sovereign Test), but never pull any _ directory back into git ... but supporting it to keep the templates and Female workflows in sync is necessary.
``````

``````text
We'll need to make all these changes in order to get things in sync for all workspaces, including ViperUI before we can close this work.  I also do want the support to be able to convert workflows (in place) to the standard Qwen V2 template.  So that could be a VT Upgrade or some kind of tab or app so as we get to V3 templates, I can apply that update and I guess it can convert in place and/or maybe a separate version created (maybe we can discuss how that works).  b) I can live with the ViperUI being push-only and never pull anything -- if for some reason I want something to be pulled back, I'll work on it in the general ComfUI install ... so Viper will always be push only.  So we do need that for sure, I do not want some of that content ever being in our repo.
``````

Answer (December 28): upgrade mode=C (in place with a backup by default; separate copy on request)

``````text
We can make the choice in the UI to override the inplace updates.  That could even allow me to generate a different engine for a workflow IF there was a need for me to tweak that prompt specifically for that engine.
``````

Viper homes, inputs and _raw (December 28):

```text
Yes - let's get ViperUI updated since we don't want it to fall behind when we are making changes to Female workflows.  Yes, it should also get the same inputs and setup - it's basically a place where I will take the Female workflows, test them as deployed and maybe copy some into my own _ folders for hand curation and testing.  But at that time it's a snapshot of whatever is in female and hence the need to be able to upgrade any of the _ workflows.  In viper, I also have workflows that are in _raw that are the downloaded templates from ComfyUI market and those should stay as they are so I have a reference of an original to start with.  I did rename them when putting them there - but didn't change them.  That's the pattern I will be using when I pull new models, templates and workflows ... which eventually may become official ST_ templates if the models work well.
```

V3 direction (December 28):

```text
This is a good piece of work to make sure that what we have built isn't totally tied to ST workspaces and the filenames and all the custom pieces are flexible.  Exactly the right thing to wrap up ahead of working on the V3 templates and all the additional flexibility we'll want to provide with poses, background, and other injectable pieces from within ComfyUI - seeing these tabs gives me great hope that we can do all that and reduce all the duplication we have with poses and make things like backgrounds and other aspect more dynamic across all workflows.  That said - sometimes I will need pre-generated and more curated ones, but other times we're more flexible and the client GUI or CLI can control those parameters and the pieces work properly.  So far, this is turning out to be very optimistic for me!
```

_raw everywhere and the general ComfyUI install (December 28):

```text
The _raw rule should also apply to any ComfyUI installs that support the ST work.  Even the general ComfyUI install needs to be setup so we can decide what small things to put there as well - since that's a place outside of Sovereign Test where I might try new templates if I don't want them in ViperUI ... basically ComfyUI install is a SFW environment where the same push/pull rules apply - but I need to sort out what general things I can or should push to ComfyUI - right now it's nothing as I haven't used that as much - but plan to as we get all these advancements.
```

General ComfyUI install contents (December 28, answer to the setup question; plain pull allowed: yes):

```text
To make it most simple and we'll push Models, Angels, Sisters inputs and setup Female workflows ... just so there is something there.  Unless there is a more appropriate set of workflows you can think of.  It needs to have some end-to-end in order for me to get the raw templates for new items and try to make some _custom prompts to test those engines/models with.
```

ST Queue for one or more chosen workflows (December 28; design approved, plan build order):

```text
Did we build the ability for a single workflow to be opened up and to run a queue of inputs and engines for that single workflow?  Similar to the current queue node in the workflow, but supports different engines?  Not sure if that can be a custom node or if we need another ST Queue tab to support that instead of a batch.  Basically it's like the Batch, but instead of choosing a workflow folder we'd use the current open workflow?  I wasn't sure how it would need to be written up to work across engines and if we needed to, we could figure out how to have me first select a workflow folder and then show the workflows in that folder and I pick one or more - that would also be fine.  That way the ST Batch can focus on just folders and the ST Queue supports the additional workflow selection.  Trying to keep things simple as much as I can and not dilute the ST Batch.  What do you think of that - while also checking on all the other things we are doing.
```

First-class `{engine}` in the filename prefix (December 29; option b chosen):

```text
So the way we have the outputs for the engines needs some thinking in how things are organized as we look at how the dynamic processing of templates will be working.  Specifically I am thinking we always want the engine called out for even the Qwen version - which is currently our "base" engine - but if you look how the output is for something like B:\Comfy-Desktop\ComfyUI-Outputs\Sovereign Test\sovereign-females\Models\victorya_vale\4_Wardrobe\armor\themes it holds both subdirectories for the other engines, but the main qwen version is directly in that directory.  I know that's how the workflows are organized today, but I am thinking we might need to look at the custom node we have and figure out how the {stage} and {engine} could be used without duplicating the engine when it's already in a subdirectory.  So I need to re-think how things are working - but ideally, I'm feeling like {engine} is something the custom node would need to be able to use for organization to keep them all at same level instead of this mixed structure.  So, let's pause and think about how we might either a) organize them differently to start with and what that imact is long term - but if we just have a single workflow and don't have multiple engine versions generated, I think I'd prefer to keep this directory like it is and we'll remove all the statically generated versions of additional engines  or b) modify the logic in the custom node that generates the prefix to incorporate {engine} into the path and we could put it at various locations in the structure maybe it's after {stage}/{engine} (without duplicating it in stage) or before stage {engine}/{stage} ... I'll need to do some testing on multiple variations - so probably need some of them added to the layout selection as well as in the custom one.  So - I am leaning more on the option b) than a) but want you to think about it.  I suspect b) has much less impact on how things are working in the end - it's just dedupe the engine from {stage} if it's there and allow {engine} to be present wherever it's needed (including the filename)  it makes {engine} more of a first class field than buried in the stage - like we might have it done for now.  It also needs to be flexible when other engines are added over time so it should align to how that will be working.
```

Every tag visible on the node (December 29):

```text
Lastly - I like how you split out {variant} as a tag to be used potentially and it makes sense to show that split out in the custom node as well - so {engine} and {variant} values show up in the text fields in the custom node so I can get use to what the variable expand to.  We should make sure all {tags} have fields and we put them in the normal custom order on the output of the node.  That'll make it very clean and clear to me as I pick options.
```

Resolved values not visible on the node (December 29):

```text
It doesn't seem like character is showing a value on the current output in comfyui as I check that out, so something isn't wired up or maybe I don't know how it's supposed to show the values like character, named and id on the custom node.  I see the full resolved filename afterwards, but thought that we'd also see those values on the custom node as well.
```

Following the running job from ST Queue (December 29; answer: build with the engine-field work, on by default, also in ST Batch):

```text
I'm also curious in how the ST Queue main "tab" that's used for the dynamic queueing could or should refresh as workflows are running.  Basically, I like to be able to have the workflow that is actively running up so I could see the information on the custom node as well as the output which includes the image compares.  Not sure if I'm explaining what I want - but if I run them all manually, I can switch to the active workflow and it shows those output in the nodes as the workflow runs.  In this case ST Queue is open on the sensenova template and only show the output of the sensenova runs (and it's not refreshing the input image or values custom node) and it does update the output image and compare images for sense nova, but not for qwen21, firered or others and I don't know how to pull them up to see them since they were all dynamically created and don't exist as static versions.
```

ST Jobs badge, next jobs, event refresh and ST Assets (December 29):

```text
Also, is there a way for ST Jobs panel to show the number of active jobs running in a circle on the panel just like the Job History and Assests show values?  The problem is job history is capped at 200 and I can see the number on ST Jobs, but I have to select that panel in order to see it.  Would be nice to have the real total jobs in the queue visible and not just the 200 cap.  It might also be nice to have ST Jobs show the next 5 jobs waiting in the queue at the bottom of the list.  AND is there a way for ST Jobs to refresh immediately when workflow finishes it's run instead of the every 5 seconds poll - or is that how the existing job history and assets work.  It seems like there must be hooks for them to display things based on events within the system, but I'm not sure how that works (instead of me pressing refresh or the automatic timer/polling).  Just trying to add more work for you - but these are my thoughts as I am using it and waiting for the larger batches to finish and watching things and then wanting to see the actual workflow that is running, when it finishes compare images and such.  I'm also thinking we'll need an ST Assets variation of what Assets is, but if you select one to view - it can show you output of the image as well as the source image and even allow for that image compare.  But that can be later work - just record that for now.  What we're building it a great way to leverage comfyUI instead of a completely separate UI at this point and it gives me ideas and things to try that work decently enough.
```

Delta processing and fewer pre-generated workflows (December 29):

```text
It can come after we get these other updates done - but I thought we already had some level of delta processing that would only publish out updated workflows and not the entire suite.  One other option is that with the dynamic ability to support engines now in the ST panels - I don't feel like I need the pre-generated versions of any at this point, so would that also cut down on some of the deployment time.  Basically we can look at both delta processing as well as trimming down on the number of workflows pre-generated.  I know that poses are also blowing up the number of workflows as well - but that's part of the V3 work, which what we're doing is a foundation for that - but we're not yet altering prompts at runtime, just generating new workflows from existing prompts.  Dealing with poses will be a huge improvement as well, so what we're learning here is awesome for inspriation.
```

Keep every engine for 0_Edit only (December 29):

```text
I agree with both 1 and 2 above.  We do not need FireRed all over the place.  What I think I do want is to leave the 0_Edit engine variations availble and include FireRed in that as well.  The reason is that is the one place I start early with images and that's where I might want to manually adjust prompts and save them as _custom or _curated versions - so having those pre-generated for all of 0_Edit is fine ... once we get the {engine} and {variant} into the custom node so that the qwen version has it's own subdirectory - even though the workflow is in the main folder.  I think that's a reasonable compromise on the total number of workflows and yet gives me a place where I can see all the nodes and fiddle with things in a variety of initial work.
```

Engine roles and choosing saved source images (December 29; next series):

```text
As a side note - the reason I still like Qwen as a default is that using it to just test various things - it's fast and decent output.  Ideo is fast as well, but it's output and camera angles aren't consistent enough to be my "default".  Qwen 21 produces much better output than Qwen, but takes longer and I like to compare what Qwen does as a baseline for all other engines.  Regular Qwen generates more "cartoonish" type output than the others - which is also fine for quick tests of complex scenes as well.  Once we get this alll sorted out - there's a few more things to be able to think about with ST Batch and ST Queue in being able to select source images and not just source folders and counts of images - that's fine for a general and initial run of a complete set of images.  But as we move through phases, I'll need a way to review the output from previous runs and store those somewhere - like in inputs under a subdirectory related to the image so we can use that as source for the next set of workflows to pick.  Basically when doing a wardrobe, the output is much better if I pick a generated image from 0_Edit without a background and either in a pose already or a specific image I like ... I had been using the ability in the image selector that shows all generated ones and then you can pick one to use - so we'll need a better image selector in the ST Queue or ST Batch if we wanted to pick a few images and get them into Inputs so we "save" them instead of having to remember which generated image I did run.  Just more things to think about for next series of updates after we close this branch.
```

Countdown badges on the queueing tabs (December 29):

```text
If there are other badges on the other sidebar tabs that make sense to expose that would be fine as well - like when a large batch is running and it's going through hundreds of images - it would be cool to show the batch decrementing as it is queueing up larger numbers.  As long as it's reactive and decrements along with the generation.  Whatever makes the most sense - once we confirm the badge on ST jobs works and those should be simpler to update since the loop is running and it knows how many it should generate and how many it has already generated.  Just thinking again - which always get me into trouble and additional work!
```

All engines and templates in every install, composing from curated workflows (December 29):

```text
I checked on ViperUI and I don't see all the engines available in the ST sidebar tabs - we need to make sure that whatever _templates are deployed are able to be used as the engines - even in my _curated and _custom workflows I have setup.  As long as you can pull the prompt from the selected workflows - we should be able to support the dynamic use of all engines available.  As we add new _templates that are different setup - we should also make sure those are available.  We can have the simple check boxes for now for the "standard set", but also should allow a drop-down to pick from any _template to use, so when V3 templates start to be produced we can use those appropriately as well.  We'll have to fine-tune the ST sidebar UI's over time - but that's fine.  Just taking things slow and incrementally as I see and find those potential issues.  ... which reminds me about other VT things we were thinking about being able to convert any of my _ based workflows into one or more of the templates for use.  So, instead of queueing them and throwing them away, we'd generate them or updated in place.  I don't recall where that was in the plans - but we will need to switch from the Sovereign Test to the Viper UI workspace at some point and finish off all those pieces.  For now we focus on Sovereign Test to prove all the sidebar tabs are working - which I see the badge worked on ST Jobs - so that's cool.  Just looking at what are all the things we need to get done in the sidebar custom pieces before we can finally close this branch.
```

Output naming for composed `_` workflows and the upgrade goal (December 29):

```text
Parts of the filename may conform to the standard - so we'd attempt to use it and if it's a purely hand-curated, just keep that directly.  Once I can upgrade them to at least the standard Qwen template or any engine - the filenames will then conform to the standard ST naming.  Just wanting to make sure my goal is clear that eventually all my _curated or _custom or _dynamic or whatever _ I use for the directory stucture will get converted to a standard and I'll only be using non-standard templates when testing with new "_raw" versions at the time.
```

Engine and variant in hand-crafted prefixes (December 29):

```text
For a purely hand crafted, we can inject the engine and variant pieces like normal - because we can know those from what we are doing.  Just so that the output does carry the engine used properly - even if it doesn't include other things.
```

Follow running job error (December 29):

```text
Let's continue with all the plans - and also I noticed that " Follow running job
Show running job
Cannot show it: Failed to execute 'json' on 'Response': Unexpected end of JSON input"
```

Dynamic engines not rendering (December 29):

```text
I'm also noticing that this last run I did the dynamic engines for ideo, nova and qwen21 did not render - only Qwen and FireRed as I think those templates are pre-generated ... so we might have messed something up.  But the ST Live worked - although the view it chooses may need to be adjusted, but we can deal with that later on.  So include this investigation in the work as a side task so we can make sure that our dynamic workflows are working again.
```

Template node positions (December 29):

```text
As a side note - I updated many of the _templates to re-position some nodes in the standard templates we use - so we'll need to pull those back and get them into a full refresh and regeneration.  Most Qwen versions had the ksampler node way at the bottom, so I moved things around and on the MiniMax I adjusted the video size.  Basically check for what I did update and we'll need to pull those back from Sovereign Test into the main library.
```
Data-coupled tests and dynamic engines still failing (December 29):

```text
IF we have tests that we find are coupled to the wording in the data/art files - we've been trying to loosen up those tests so that they aren't dependent on the data/art which I can edit - that is something we wrote up as guidance a while ago as well.  But I am still experiencing issues with queueing up all the dynamic workflows again - only base Qwen and FireRed seem to work now, so I definitely broke something along the way when we were making updates.
```

ST Live not following, and its view (December 29):

```text
ST Live doesn't seem to be loading the images and I don't see values in the character, engine and variant on the prefix custom node.  So, something isn't refreshing right in ST Live any more as it's not following the running jobs.  But ST Queue did work with checkboxes of engines - I have not tried the list selection yet.    You can do some playwrite work to verify the running gui in the pinned page as it's live and running with jobs remaning.  I will let you take over navigation and you can verify.
```

```text
when the ST Live switches - is there a way to change the view so it at least fits to size or can I change the view in the main template and use that for how ST Live pulls up a view?
```

```text
Whe switching jobs - what I am intested in is seeing the input image and the output image nodes and the prefix node.  So that's the type of zoome I am looking for - and likely the left side will sidebar open and that's where some of the nodes with test are displayed and overlap so I can see the images.  I am also in process of tweaking the female data again as I test all the templates.  It'll cause another major regeneration, but we should couple that with dropping all the FireRed templates and adding them to the 0_Edit series ... I'll then get back to the placement of {engine} and {variant} testing.
```

```text
If you check the current view - this is a decent one
```

```text
That works for that template - but will that process work for other templates who are arranged slightly different?
```

```text
Not all have the compare images - but actually would be nice if they all did for images - video is different story.  But the original Qwen was built prior to the compare images being available and working - so it doesn't support all that - but I suppose it could at some point as we work on V3 versions of them all.
```
ST Batch and ST Queue framing (December 29):

```text
It would be cool if ST Batch and ST Queue tabs would center like the others as well - but it's not as big a deal as with ST Live.  Add that to the list and then let's get going on the next set of items.
```

Engine from the workflow's nodes (December 30):

```text
I don't have the engine name in all my _ related workflows, so it's probably better to look at the nodes inside a workflow to determine what the engine actually is instead of the filename - at least as a fallback it should check the nodes and models selected.
```

```text
That'll be more flexible when we add more engines/models to the framework overall for dynamic processing.  I expect to add Mage Flow and Flux and a few others in the plans and don't want to have a ton of separate "hard-coded" aspects.  We need just a single place that identifies an engine and how to determine if a workflow is based on that engine.  So we might have sprinkled hard-coded things around now, so we'll have to circle back on that aspect as we go so that in workspaces.json we can simply define the engines and how to determine what engine a workflow is based on so it's easy to select and determine what engines exist based on the _templates we finally provide.  If that make sense.
```

```text
I wanted the Qwen output to include the engine - that was a fix we were looking for.  They won't reside in a qwen folder, but in the main folder as the default workflow, but the output was supposed to reside in an {engine} folder.
```

```text
Treating everyworkflow with the {engine} is the proper way and since we can get it from our new approach - we should always provide an {engine} in the prefix
```
ST Jobs ordering and thumbnails (December 30):

```text
One additional thing to add - let's move the Next Up head of Last Finished and show them in descending order of next 5 so that it looks like they are doing "down" into the last finished.  That is sort of how the Job History is organized.  I'd also love to see thumbnails that are clickable to pull up and view an image in the completed/finished list.  What we're building is a very advanced version of the Job History and I just want to borrow the little things I did like about that one.  I don't want to add a lot of clutter - but those small thumbnails are nice.  Basically adding some "flash/flair" to the sidebars to make them look professional and not just an "alpha" version.  Some of that can also come later, but I want to add those aspects into the plans to do.  If simple, we do now - if complex we do later.
```

NT10 ST Upgrade (December 30):

```text
I'll have to wait on the restart for a bit, so we can jump past that and work on NT10 and the conversion - I can copy some older ones that don't yet have the filename prefix nodes into them - but even what we have might be older already in _custom to get converted and would even just move the one ksample node and get it re-aligned if we kept them as Qwen standard or maybe we can also choose to upgrade them inplace to Qwen21.  That'll be some of the testing we can do with that piece of upgrading work.
```

```text
Basically - following the same type of directory structure as the generated ones used to and handling exception cases like a FireRed one existing in same directory as Qwen ones - like in 9_Heros --- which are some of my very "first" workflows many, many months ago.  All hand written from scratch.
```

NT10 variant from the folder name (December 30):

```text
With the upgrades of the workflows - like in _custom ... when inserting the engine into the spot - can't we assess what is the {variant in the filename} if it's somewhat following our directory naming standard - like the ones in 0b_Background the directory matches up to part of the name, so it would go with 0b_Background_{engine}_{variant}.json as the name?  That works in that case and likely in most of my other ones as well.  We should check ... in some cases in originals I have Edit_ in the name as well - but the 0b_Background still matches.  Those are closer to the naming.  I also added _dynamic which are also a variation of Qwen with the prefix in place, but not up to date.  In these cases you can see that the standard Qwen no longer carried the engine name in the workflow as I was experimenting with that concept because if I change over to Qwen21 as the standard it would then rename every standard workflow.  So what you're seeing here is a preview of how I think the generator should be working and now that we know how to get the engine out of the workflow itself we can still included that into the output so we know which engine generated the output - which is important.  Anyway, making sure we can attempt to parse out custom ones without an engine in the name and put it into the same type of spot as we do with others.  All good stuff.
```

ST Upgrade used, cascading next and ST Jobs fallbacks (December 29):

```text
I ran the ST Upgrade on the 09_Heroes and it worked I did a couple upgrades and am now running batches to prove that I can run the ideo, nova without those existing in the upgrades.  This is awesome work!  Making the batching up things in ComfyUI pretty awesome when using base inputs - the next major thing will be cascading and using generated images as inputs into later phases of the workflow and sorting out all the mechanics around that and how that works with the overall library, since we'll want to save those as we go.  That said if you look at the content of ST Jobs you can see some fields are struggling with parsing in the Job as it has ? in some places - which is fine I guess since they are non-standard names of workflows, but seems like we could have more fallback logic there.
```

NT10 closed, safety prompt, polish, engines, regeneration and the V3 selector (December 29):

```text
I agree the upgrade seems to work and will test it out more later, but close that for now.  The safety prompt is fine - just so I am aware I don't make a mistake and queue so many items by mistake.  I have to step away so you can work on 3 and 4 in tandem while the remaining jobs run so I can see the output of them all against those original hero workflows.  It's a good comparison and contrast that was my initial inspiration to start with.  If you get that done we can work on 5 as well for faster regen (if that's not a huge issue or risk missing items).  AND if I am still not back, go ahead with the full redeploy and cleaning up FireRed except for in 0_Edit where all the engines will pre-generate (at least for now).  Eventually, I'll skip that as well ... but for now just keep them there as it's not that many extras.  Getting this branch closed and beginning the next phase is becoming more important.  Especially poses and also being able to choose generated images instead of just the ones in input - so we may need to build a more advanced selector from the sidebar - more like how the input image brings up a window where you can pick an image - but ours will be more complicated as we'll want to snap the selected image somewhere or choose to snap it so we can keep them and bring them up more like inputs.  So when I look at how the normal image selector works with All Images, Imported or Generated - we'd want to also support the concept of a generated image being saved back into another location so we don't have to search through all generated images to find ones we want to keep working with.  If that all makes sense and ensure it's all captured for V3 and next branch work.
```

```text
So that's why the plan is to run the initial photos through the 0_Edit series for each hero in their own workspace to remove background and adapt or change their clothing in the 1_Alpha phase to get the primr and bare images and those are what I will take into a scene.  I think that needs to happen is for qwen 21 to do most of the work or to use another engine as well to get the character in their armor so that the input image into a scene like the fire dragon already has her in the armor and keeping her likeness.  Maybe we use SenseNova after a scene is generated to add more flare and flash and leave the person completely alone because it has a habit of changing the face and figure.  So that's where I need to build a mental model of how to use the strengths of each of the engines and stage a series of pictures to get things done.  I can also use the final Qwen pieces for game-art or smaller things that can look more card-art like.  So that's why I don't want to settle on a single engine and have each engine available for each stage in the workflow without them all being generated and I will tune my prompts to remove extra "commentary" so it will focus on doing what it needs to do.  For now, the prompts always rebuild everything, but we did have those "staged scenes" where we were getting ready to test how that will work.  Just hope this helps you understand how and why we need to be able to "snap" the generated images ack somewhere and we'll use them in series of workflows to get a final card together.
```

```text
FireRed doesn't make the best images as it can change hair and other things the way the prompts are - so that's also things to work on as we figure this all out.  If we can improve prompts where hands are missing or hair changes in the lower phases.  There's things in the prompts that might need tweaks.
```

```text
Sometimes hands are hidden behind the back - likely due to some or the prompts to remove objects from hands, which is needed in some Sisters and Angels originals. But sometimes the prompts work well if you generate multiple images using same workflows.  So that's the trick with these lower level edits and what they do.  Sometimes the background is removed and expanded, sometimes not.
```

```text
Nova is terrible for these images - it's best used for effects, I think.  Ideo has odd camera angles, but is useful in certain "more realistic" poses.
```

```text
It's amazing that sometimes any of them get a nice image, but consistency with qwen21 seems the best at keeping as much original when removing background and adapting clothing when keeping the pose - at least that's my human experience.  Maybe not always, but that's where trying to figure this out is key.
```

```text
I've also found that reducing to a bathing suit sometimes even leaves part of the suit in place when making celestial armor so, it comes down to getting the right image and right prompt with the right engine - which you probably already knew anyway.
```

```text
I like keepers - those are the ones that eventually will make our Shiny or Holo cards - it's those keepers especially at the beginning that will matter.  And in the process we'll figure out if Nova or Ideo can help in with "effects" or "polish" type stages without distorting the person so much as I see them do often.
```

```text
FireRed is my next favorite for backgrounds, but if there's too much for FireRed to do it missing many aspects - so it's also got purposes and points where it is better.
```

```text
I'm also not sure which pose or poses is right for 1_Alpha and hence the barrage of them available.  The straight-on pose just doesn't seem to show the body well enough so it's probably looking at that prompt or going with the quarter poses or something.  I was experimenting with that just to get a little side profile of the body and figure, but maybe there's a simple way to adjust some prompts that already feed those 1_Alpha images and trying to figure out what images from that phase move best into the next series to put on the clothing, armor, etc... and celestial is a key one to have so it's just painted on a bare figure and not having it look like a bikini.  But we can test all that out later after you sort this part out to get to a scene.  I'm even curious of the scene re-defines the armor or gown she's wearing and what it looks like if we send in a much cleaner image.  Later on we can get to the staged ones that don't say anything except use what's existing.  Anyway, lots of things to think about as we do this.  We're just working on the first aspects and your feedback on what works well and what doesn't will be important as it can help build a pipeline where with what we have now we could queue up series of workflows and the subsequent ones could actually take some or all of the ones generated into the next set of workflows.  Meaning, if we setup an automation flow (giving it some name we can figure out how to chaing the flows together when needed, vs. me always having to run things by handselecting items.  That's much farther down the road, but I'm sure you can understand how it should potentially work after you do things like this.
```

```text
Yes, we can't generate all of 1_Alpha if that's what you were doing, there are far too many there - so we have to pick from 1_Prime and 2_Bare for the base flows and maybe 3q pose.  Just trying to figure out what you were doing with your selections.
```

```text
I do see images being output, so seems to work - just a UI warning while running.  So that means we need to work on where we store the keepers and how you use them?  Like maybe we need a new location under the ComfyUI-Desktop/ComfyUI-Keepers and follow a structure like the inputs per workspace and directory naming?  I guess I don't know where to put them so we can use them properl.  Or we put them into the ComfyUI-Inputs somewhere, which maybe make sense like we "uploaded" them, but put into a proper location using same type of directory structure.  Because that's what I'd like do if I wanted to "keep" them manually.
```

```text
location=person, unchanged=true, exclude=Yes - and No - meaning, if it's a good one we need a way to keep it as a Keeper and not have clutter.  But in runs like this maybe we just reference the generated image unless we keep it?  I guess I don't know exactly how to "pick" a keeper within this process.  If you follow.  For now, what we're doing is fine as it's "testing" a process and sometimes maybe we do --keep them in a run or I can check a box in the UI to do that automatically and sometimes I'm just playing around and don't want to keep them.  If that makes sense and isn't really an answer
```

```text
Sorry - if they aren't the 1248x1664 or standard workspace size (since some machine have other sizes) we'd want to resize them and pad them, but I thought all the output was coming out properly from the runs.
```

```text
I am also ok with discussing a rename if needed, but I probably wouldn't have renamed, just copied them in so the filename still tell me which workflow it came from directly.
```

```text
We definitely need to keep the meta-data as well ... it's all about traceability of image to image
```

```text
Yeah, we may eventually kill the original Qwen engine if needed - but it's useful as the early prompt testing tool since it's fast and generally reliable in how it work.  Just not nearly as good output as Qwen21
```

```text
For this test - it's fine, we're still learning and inventing on the fly - we can re-run a full test again later - hence the desire for me to have this somewhat automated to be able to build a chain of workflows to execute in a manner like this.  As I will need to do this sort of thing for each hero.
```

```text
I think for simplicity to start, we don't pause for me to pick right now and just run them all through - if we only generate 2 or 3 runs ... the auto pick would be more desirable if possible.  It could also be a selection made to specify which of the 3 options to use.  Sometimes, I might just want the entire run to run through and see what happens without picking any directly.  But auto-pick if reliable is the most useful.  Hand picking would be when I have more dedicated time and want it to be interactive.
```

```text
What we can do after some of this testing is only include the right workflows at the right stage - avoiding running some ones we know aren't the "best" options to pick.  Kinda like the check-boxes pre-selected in a batch ... but if I am interactive, I could include others - to test.  If that makes sense.  I envision a new ST Chain sidebar that could have a pre-configured set of chains we know we need but I could also build a custom chain as well.  Or even pick from existing keepers that I do hand-pick or auto-pick as real keepers.  Lots to think about.
```

```text
When starting with keeper - a chain could start at any stage.  Meaning if I do get a solid 2_Bare or 1_Prime I want to always use - I would just work with other phases - like if I wanted to change hair - we do that in 2_Studies or if I wanted to change Pose or try on certain things in 3_Layers ... so that's where those other ones come in ... we might put her in motion with hair flying about or pre-pose a blowing kiss so that when the armor is put on - the pose is already done - or maybe it's reverse.  Maybe my stages aren't the right order - but it all depends on how we get the right photo into a scene so that the scene can focus on background, effects, etc... and not on the hero or her outfit or even her pose.
```

```text
That's what the existing "workflow" selection was about to start with - but we're turning it into so much more about how we can build the chains to make things more automated than me having to "hand walk" the images up and down the stages
```

```text
I'll be very curious on which keepers you ended up picking at which stage to see if that matches my own eyes and visual appeal.  That's going to be a fun discussion.  I also had to hit "ok" to queue those - so something didn't automatically do that.
```

```text
Qwen 21 should turn the body - so maybe the prompt needs more work on that one ... the existing prompt wording was tuned for the standard Qwen and hence the need to revisit some of the things with Qwen 21 and other engines as we go.
```

```text
Which is also why I wanted to get Poses to be injected dynamically instead of statically generated files ... so we can work on the wording and apply the poses in any workflow - not just where they are pre-configured.
```

```text
If you find wording to change in the actual data/art we can do that as well - once we figure out where some prompts have cue's that aren't right or cause Qwen21 some troubles.  That's also some analysis I want to do to trim down on prompts that might be excessive - but they ended up that way to get standard Qwen to work - but I feel like Qwen 21 is my target.  I also noticed that we have some of the hair coloring coming in to later photos and that the raven armor isn't the same armor that the scene describes, but that's fine for this test - in an ideal world we specifiy more effects on existing armor in the scene instead of describing the armor again ... if that makes sense.  The scenes were built to take an original or bare or prime image and construct the entire scene from that - the concept of having armor keepers came later so that's where a "staged" scene was going to come into play.  If that also makes sense.
```

```text
The one other thing to say is that for the scenes for Drakness - they will be necromancer scenes and the fire dragon isn't really her's so when we see the purple outfit coming through - the scenes in Drakness are expected to use her effects.  In the Sovereign Test he colors aren't pushed into the prompts like they are for her actual character - that's something you might not know about.  So - that's where we'd need one of her actual scenes with her colors to get the scene to render with all the proper purple and necromancer effects and colors.  I think some of the early 9_Hero are necromancer based ones ... and it seems like you found at least one
```

```text
I also think some staged were looking for the background to be there as well and just add effects ... not that I recall.
```

```text
So we'd get a scene and maybe the effects were not as good - so we came up with that concept of having those staged ones to just push effects and such
```

```text
I had to restart VS Cod and Comfy UI - so it's all restarted - sorry for interruption.  I have other outstanding data art changes that haven't landed - so we can just worry about Sovereign Test for now and regenerate that completely.  Once we get this done - we'll refresh the others and we'll eventually do the real chain testing in the workspace for Drakness and other Angels and Sisters ... but in Sovereign Test we can mix-match things and just observe how things happen.
```

```text
You have a lot of knowledge you gained in this process and what I'm wondering is if we need to write up a docs/design on how the chain would work - and consequently we should have written up design for how all the side-bars would work, but we just did it all on the fly as we went.  I want to make sure that your knowledge isn't just captured in a docs/plan - which is for the execution of a plan that ideally should be based on a docs/design or some other document that outlines the goals.  I did get a little sloppy in how we're working as I was just trying to close out the work on this branch - but keep getting side tracked with all these things we do need to do before we can get to the V3 and more dynamic prompts and this is KEY FOUNDATIONAL learning for me.  It might be a few documents, one on the analysis we did to figure out which engines did what and how we rated them - I think that's likely in the template analysis document (which there are more workflow templates I want to use) and we'll need to build on this work as we want to test some other templates.  But what I have learned is Qwen21 pickup up on more queue's that Qwen ignored so the prompt trimming is going to be necessary ... which might also explain why in bare feet they are still on tippy toes - which actually is fine as it looks better than flat feet -but that might mean we should have a better cue in the prompts - especially our KEY ones ... which as we continue the journey, we'll "hide" some of those workflows from being generated - but still keep them in case I need to bring them back.  All part of the concepts of learning and eventually trimming down on all the pre-generated prompts and getting things more dynamic - which then serves the purpose of all sorts of various prompts in some stages.
```

```text
What we're building now is essentially the comfyui runner at the CLI and we found a creative way to use the UI sidebars instead of an independent running GUI - but ultimately we could build that if we find out that we hit the limits on what we can do in ComfyUI natively.
```

```text
You can also add run timings from our work since we started to track that as we're working.  But for some reason Qwen21 seems to be taking longer than I recalled, but maybe it was always 40s runs ... which with Qwen is super fast in Turbo mode and useful for playing around and it's "decent" but not the best ... which reminds me, we could always test Qwen in non-turbo mode to see how that performs as something to do later on and not get distracted by it right at the moment.
```

```text
Are the timings for all the previous runs saved or lost when we restart things?  That could also be an additional feature to consider in all this.
```

```text
We're definitely going to need to hit the poses work in V3 - assuming we can get enough of these items wrapped up to close out this branch and get started officially on the V3 work.
```

```text
I agree that we can disucss which are non-gating items to move to V3 so we don't forget something I might find important still.  We got side tracked with chains - because I saw you doing them before we could design them - but that's fine as it lead to the concepts we have in the design.
```

```text
regen: How complex is this - as it will aid in getting everything refreshed, which is an item we planned to do before we can close this.  All workspaces need all the tabs, including ViperUI and others.  So, if easy enough we do it sooner than later for performance.
oldshapes: We did offer up the ST Upgrade that converts older ones - so isn't that what we did already?  Or did we skip or miss something.
sizes: I think I'm more about having sizes per machine - given capacity.  Beacon's machine is setup workspaces for 944x1104 and this one for the 1248 size.  Default to 1248x1664 as the standard and let Beacon set his specifically - but it's also global for his machine.
adopt: I think what we'll do is revisit this in V3 because I think I still want the standard Qwen around, but upgrade with all the additional nodes like compare images and such - so I still have it available.  I need to re-think how we organize the directory, but if I do pull up a workflow and run it by hand - it should be the Qwen21 version - not Qwen.  But again, can be V3 since the sidebars allow me to work there for Qwen21 and in 0_Edit we have them all available.
other: I think most of them are V3 - we just need a few things completed and I think we're finally ready to close our this MAJOR PR
(poses=V3 lead item, selector=V3, chain=V3, trim=V3, hide=V3, timings=V3, polish=V3, denoise=V3, rebuilds=V3, nt9misc=V3, missing=Close here, assets=V3)
```

```text
(December 30 choices) agree=true, next=v3plan; layout=split, poses_lead=true
```

```text
We will want to follow the archive process for all our documents.  So, we should actually ask Beacon to do a final review of all open docs/plans after we're done to make sure that docs are archived that are completed and all our docs are clean just before going through the merge of the PR.  We're leaving the workspaces in an inconsistent spot - so that's something we do need to work on as well.  But I do want the custom panels deployed to all workspaces including Viper UI if they aren't there already.
```

```text
(December 30 choice) route=none; user: I guess we leave them out - I'm confused how we were tracking this work before because the art work did transfer from Beacon over to you earlier as this machine is the one we needed to test with.
```

```text
For anything not found - I guess we just handle it by selecting an image that does exist - or if does turn out to be a lot of work, we just deal with it later.  I was thinking it was a quick win - but maybe not since it takes so long for the process to figure things out.
```

```text
I don't need to confirm the image switches, just do it and if we need to regen and refresh everything over night while I am sleeping you can do that.  I will put you on automatic so you have the power to get us to be closed out.
```

```text
I need to start working on the Males and Dragons next ... but need to get the Females finalized and working properly.  But we are so close now.  I'm sure working on the Males will bring up it's own set of issues - but hopefully just focused on art or prompts and such.  So, if those workflows for Males are all placeholders that's fine.
```

```text
One more thing to add to V3 - I'm considering whether we can combine the ST Queue and ST Batch tabs into ST Queue and instead of selecting the active workflow or a workflows directly the drop down has an option to pick folders instead.  We'd then adjust the GUI to account for these 3 selections and then I think we only need a single sidebar for queuing and in the future if I think of other options to add, we just add them in a single place.  We can also revisit different approaches than the drop-down, but I think that suits the queueing needs in a single place.  Please quickly investigate and if you think it's a good idea add that and add details to the st design doc for the panels so we don't forget the design you come up with.
```

```text
I tested with open workflow and it previews but won't queue the jobs with that option in current state.
```

```text
Add into the ST Queue thought - we might also want one that if I pick the open workflow it can also just use the selected photo - so works more like the standard "run" but it uses the engines chosen instead of whatever template was open.  This would be cooler if that was also able to have a floating bar like the standard "run" bar or an adaptation to that as well.
```

```text
I have completed BC2 in sovereign test, and all things look good other than the few we discussed and I did verify the open folder fix.  So, I think we're good to close at this point.  I did manually update a workflow that I would like reset as well.  One of the celestial ones I was messing around with prompt while testing the open workflow queue.
```
