# 2026-12-22: candidate image-edit templates

**Status:** holding (workflow stream). **Gate:** Beacon's V2 rollout to
every workspace and Harbor's acceptance of the
[December 22 regeneration handoff](../handoffs/2026-12-22-harbor-workflow-regeneration/README.md).
Implementation runs on the shared next-phase branch, alongside the
[V2 prompts prototype](2026-12-22-art-workflow-v2-prompts-prototype.md).

**Stream:** the workflow stream. Harbor leads this plan (new models and
templates); Beacon leads the prompt prototype. The machine is Harbor's
(RTX 5080, 16 GB), which is faster than Beacon's.

**Evidence:** the dated
[template analysis](../art/template-analysis-findings.md) holds the
candidate list, model sizes, turbo options, licences and external
benchmarks. This plan orders the work; it does not restate that analysis.
The stage-template rules are in
[workflows/README.md](../../workflows/README.md#stage-templates).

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
| Mage-Flow Edit Turbo | 4B model, 4 steps: the fastest candidate. An STx wrapper (`ST2_MageFlow_Edit`) already exists in [`_archive/templates`](../../workflows/_archive/templates). 13.4 GB. | The best optional pick if speed matters; likely a lower quality ceiling |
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

- [ ] **P2 ai** NT1 Look at the raw stock templates first. Before
  wrapping anything, run each downloaded candidate's stock template in the
  base ComfyUI workspace on two or three identities and one edit prompt,
  and note obvious failures (identity, speed, VRAM). Download one model at
  a time, in candidate order. Write outputs only to a test folder.
- [ ] **P2 ai** NT2 Build an STx master for each candidate that passes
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
- [ ] **P2 ai** NT3 Candidate engines in the generator (small change).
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
  [workflows/README.md](../../workflows/README.md).
- [x] **P2 ai** NT4 Choose the sample. *Superseded (Dec 24, user):* the
  whole Female `0_Edit` series (45 workflows per candidate) instead of a
  sample, as the place to test how the existing prompts work with each
  model.
- [ ] **P2 ai** NT5 Generate, deploy to Sovereign Test and run the
  comparison. For each candidate, run the sample with the same inputs and
  seeds as the Qwen twins, in turbo and full quality where available.
  Record seconds per image, peak VRAM and the identity score from the
  likeness tooling, and lay the images out side by side.
  *Progress (Dec 24, Harbor):* generated and deployed to Sovereign Test
  (135 workflows, same inputs as the Qwen twins). The renders and the
  comparison are the user's next step.
- [ ] **P1 you** NT6 Judge the results: adopt, keep testing or archive each
  candidate. An adopted model becomes a supported engine through its own
  change. Update the [template analysis](../art/template-analysis-findings.md)
  with the measured results.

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
