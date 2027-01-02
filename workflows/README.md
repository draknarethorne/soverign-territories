# Workflows

Workflows are generated from the prompts and stored by **set**, mirroring `prompts/`. ComfyUI workspaces are **deploy
targets tied to sets of cards**: each set has a *home* workspace, and which workspace serves which set is configuration
(`workspaces.json`), not folder structure. Generated repo files are masters;
custom workflows are edited in their owning workspace's `_custom` folder and mirrored back.

```text
workflows/
  <set>/<Hero>/<Hero>_<Engine>_<Stage>_<Name>.json   generated: Qwen, FireRed and MiniMax video (tracked in git); set = prompt group
  _templates/                                    the official ST0-ST6 stage templates; new workflows are cloned from them
  _custom/<Workspace>/<Kind>/...                 custom workflows (Kind: Curated, Shots, Snaps, ...); never regenerated
  _custom/_archive/legacy-stores/                 preserved unmatched versions from retired custom stores
  workspaces.json                                workspaces, homes (which workspace is home for which set), engines, defaults and excludes
  _archive/                                      old layouts and hand-made copies (ignored)
```

## Quick reference: the commands you will use most

**Preview by default (Oct 2026).** The low-level `deploy`, `pull`, `make`
and `inputs` commands preview unless you add `--apply`; `--dry-run` also
previews. Their `bin\*.cmd` launchers add `--apply` by default. The composite
`refresh.cmd` is an exception: it always runs prompt generation, which writes
generated prompts, even when `--dry-run` is supplied. That flag previews only
its later workflow and workspace phases. Use `prompts.cmd --dry-run` for a
no-write prompt preview, then preview `make` and `deploy` separately.

The options were simplified at the same time and the old switches are gone:
`deploy --include custom,staged` and `--mode new|existing|overwrite|rebuild` select extra kinds and generated update behavior. Custom restore never overwrites workspace edits. `pull --only templates` handles ST templates separately; ordinary `pull` mirrors the workspace's `_custom` folder. Hero/stage pull filters, `fork`, shot-only pull and the curated/test/shot store split are retired. `inputs set HERO|reset|photos` replaces `inputs --set|--reset`.

Run the scripts from a terminal or double-click `bin\menu.cmd`
(`bin\help.cmd` lists everything). `refresh.cmd` applies by default;
`--dry-run` still generates and writes prompts before previewing its later
workflow/deploy phases. The prompt step lists changed prompts, while workflow
and deploy previews compare against prompts already on disk. STAGE is
optional: `poses`, `head`, `scene`, `hair`, `motion`, `armor`, `clothing`,
`video`, `studio`, or the `scene` class.

| I want to | Run |
| --- | --- |
| Check the data is valid | `bin\validate.cmd` |
| Regenerate art prompts from the JSON | `bin\prompts.cmd` |
| Refresh all active homes, or one hero/set | `bin\refresh.cmd` or `bin\refresh.cmd Drakness --dry-run` |
| Limit refresh to one engine or stage | `bin\refresh.cmd --engine firered --stage studio --dry-run` |
| Generate art and video prompts together | `bin\prompts.cmd --group drakn-sisters --dry-run` |
| See workspace placement and generated-workflow drift | `bin\status.cmd`, `bin\status.cmd --check` |
| Deploy a set to its home workspace | `python tools\workflows\comfy_workflows.py deploy --group sovereign-dawn` (goes to Sovereign Dawn Series; nothing else needed) |
| Deploy a sister to Drakn Sisters and to Drakness | `python tools\workflows\comfy_workflows.py deploy --hero Drakness` (every home workspace gets everything; add `--mode new` to protect work in progress) |
| Put a temporary copy of a set in another workspace (reels, feeds, a scene next to the art) | `bin\deploy.cmd Drakness -w "Sovereign Territories" --dry-run`, or `bin\deploy.cmd --group drakn-sisters -w "Sovereign Territories" --dry-run` |
| Keep a workflow for hand-editing | Save it under the workspace's `_custom\<Kind>\` (for example `_custom\Curated\`) in ComfyUI; any filename is valid |
| Keep custom workflows from one workspace (or all active installs without `-w`) | `bin\pull.cmd -w "Drakness" --dry-run`, then without `--dry-run` |
| Add the staged scenes (held back by default) | `python tools\workflows\comfy_workflows.py deploy --group drakn-sisters --stage scene --include staged` |
| Put the ST templates in the templates workspace | `bin\deploy.cmd --templates` |
| Reconcile home sets and templates, restore missing customs, remove finished temporary generated copies | `bin\deploy.cmd --all -w "Angel Primes" --dry-run`, then without `--dry-run` |
| Find or safely move an art piece and every reference to it (including `extends`) | `bin\art-refs.cmd where-used PATH` |
| Find art wording that leans illustrated (realism audit) | `bin\audit.cmd style` (`--prompts` counts it in the generated prompts) |
| Turn text pasted into several cards into reusable pieces | `bin\extract-literals.cmd` (preview), add `--apply` |
| Run every commit hook | `bin\check.cmd` |

**Deploy reconciles (December 2026).** Within its filters, every deploy also
moves misplaced workflows to their standard folder and backs up, then removes,
generated-named workflows that no source defines any more (a renamed or
removed card). Workspace-root files and custom `_custom` (or any `zz_` folder)
workflows are never removed. `deploy --all` with no other filter does the
whole job per workspace: every set it is home for, its stage templates,
missing custom workflows, and copies of sets it is not home for (clone
leftovers, finished temporary copies) removed once every home holds an
identical copy. A duplicate already in place is reported and left alone.
Removals are verified into the workspace-local backup;
check the run with `bin\status.cmd --workspace "Workspace" --backup RUN`. The former `setup`,
`tidy` and `cleanup` commands and their migration options were retired.

## Workspaces: one home per set

### Generic Female home and hand-frozen prompts

**Sovereign Females** is the generic Female home for prospect and potential
image preparation; **Sovereign Males** is planned and skipped until installed
and activated. Generic sources, prompts and workflows use the
`sovereign-females` and `sovereign-males` groups (no `alpha` division), and
output prefixes start `sovereign-females/Female/` or `sovereign-males/Male/`.

Thirteen hand-frozen Female prompts that earlier renders were made from are
kept unchanged under `prompts/_reference/sovereign-females/Female/` as
references to the seeds and images they produced. Generation does not read,
reserve or clean them. The older Prime workflow built from one of them is the
curated `Curated_Female_Qwen_Alpha_1_Prime_XPose.json`. A generated Prime is a
first-shot workflow, not an automatically selected final; choose a result
explicitly before using it as a downstream input.

Rendering is not automated. The reference-render pilot (`render-reference`,
`render-gallery`) is retired; the
[execution plan](../docs/plans/_archive/superseded-prompts/2026-12-07-comfyui-execution.md) records its
lessons for a separate future execution capability.

### Validation while preparation is running

Use `bin\validate.cmd --isolated --quick` for mutation tests beside a live
intake job. It copies `data` and `tools` once into a disposable short
`st-val-*` temporary workspace, executes the existing cases there with a
private ownership-checked recovery journal, propagates failure and removes
only that temporary copy. It never recovers or mutates the live self-test
journal. Omit `--quick` for all isolated cases. The regular no-argument
`bin\validate.cmd` still runs data validation, code tests and audits.
Legacy `--quick`/`--full` without `--isolated` mutate live data and must not
be used while another job reads it. Commit/push mutation hooks use isolation.

### Homes and accepted sets

A workspace is tied to a set of cards. `homes` in `workspaces.json` says which workspace is home for which set; a deploy goes to those home workspaces and nowhere else, unless you name another
workspace with `-w` that **accepts** the set (see below).
There is no catch-all workspace and no fallback: a set with no home stops the command with a message instead of landing somewhere else (that silent fallback once filled the brand workspace with 174 card workflows).

| Workspace | Home of | Also accepts, on request |
| --- | --- | --- |
| `Drakn Sisters` | the ten sisters (`drakn-sisters`): the whole image pipeline, Alpha to Video; final art is made here; `_custom\Shots`, `_custom\Curated` and test items are mastered here | |
| `Drakness` | Drakness, as a second copy beside Drakn Sisters, kept in sync on purpose (see below) | |
| `Sovereign Dawn Series` | the Sovereign Dawn cards (`sovereign-dawn`: units, pets, buildings, equipment, tactics, workers) | the Drakn sets |
| `Sovereign Territories` | the art and brand set (`sovereign-territories`: title, logo, icons, key art, plates) and the `ST?_` stage templates | **any set**: promotional videos for reels and feeds, a scene kept next to the art, media for posts |
| `Angel Primes` | the angel test bed (`angel-primes`); it never produces final artwork | |
| `Sovereign Females` | the generic Female set for prospect and potential image preparation | |
| `Sovereign Test` | the `sovereign-test` set; Sarazin is the first deployed hero; and a permanent second copy of the generic Female set (`sovereign-females`) for template and naming tests | |
| `Drakn Bound`, `Elder Dragons` | their own sets; generated in the repo, but `planned` workspaces are skipped by deploy, pull and input reset until the install exists and the status is `active` | |

Sovereign Test is active and is home for both `sovereign-test` and
`sovereign-females` (user, Dec 22: new templates are tried on the Female
set there, and the output names follow the chosen hero), so
`deploy --all -w "Sovereign Test"` maintains both. Preserve `_custom` work.
Until Nizaras is approved,
use `--group sovereign-test --hero Sarazin` for a targeted deployment:
an unfiltered refresh or deployment can include Nizaras because the set is
the workspace's home.

Home rules match on `groups` and/or `heroes`; `{hero}` stands for the hero's
name. A top-level `Reference/` folder is excluded from workflow indexing in
every workspace. A rule may also carry `"class": "studio"` or `"scene"` and then applies only to
stages of that class (the class of each stage folder is defined in `data/art/_schema/stages.json`; anything that is not a scene is studio). `list` shows the home of every hero and what each workspace accepts.

- **Homes and temporary copies.** Every set has a home (the default of every command). Any workspace whose `accepts` list names the set (or `"*"` for any set) may also be given a
  copy on request: `deploy --group G -w "Workspace"` (or `bin\deploy.cmd HERO -w "Workspace"`). A workspace that is neither home for nor accepts a set is refused, so a set can never land in the wrong place.
  The copy is temporary: when you are done, `deploy --all -w "Workspace"` removes it. Nothing is ever published automatically.
- **Duplicates in Drakness and Drakn Sisters are intentional.** While we work on one sister, a deploy puts her in both workspaces (the `Drakness` rule has a `heroes` filter), so we can
  work through issues with `_custom\Shots`, `_custom\Curated` or test items in her own workspace without polluting Drakn Sisters. Any other sister can get a temporary workspace the same way
  (add a `homes` rule with `heroes`, create the install, set it `active`) and be discarded afterwards. Deploy never treats these as duplicates to remove.
- **Only active workspaces with an install are written to.** A workspace whose status is `planned`, or whose install folder does not exist, is skipped with a message by deploy, pull
  and the input reset. Create the install, then set its `status` to `active`.
- **Customs are mastered in the workspace.** Anything inside `_custom`
  (and any `zz_` folder) is never replaced, moved or
  removed by `deploy`, even with `--mode overwrite`, or the input reset;
  only `--prune-customs` retires `_custom` orphans by moving them.
  Pull mirrors `_custom` without filename changes; no hero or name prefix is required.
- **`deploy --all -w WORKSPACE`** removes the generated workflows that workspace is not home for (a clone's leftovers, or copies you published and are finished with), but only when their home workspace holds an
  identical copy and the repo has the master; moved workflows go to the configured backup storage root and the empty folders are pruned afterwards (never a `_` or `zz_` folder, never a folder with any file in it).
  Preview first. `status` shows `published` (a temporary copy of a set whose home is elsewhere) and `unrouted` (the workspace is neither home for it nor accepts it) next to the usual counts.

All workspaces that share an output project folder (see Where files live) write there, and the `SaveImage` prefix (`<set>/<Hero>/<phase>/...`) sorts renders into hero folders whichever workspace ran them.

### V2 workspaces and the _static mirror

Two optional switches on a workspace in `workspaces.json` change what deploy
writes there; the repository's generated workflows stay standard-node either
way.

| Switch | Effect |
| --- | --- |
| `"v2": true` | Deploy converts each eligible root workflow (one top-level `LoadImage` and one `SaveImage`, `SaveImageAdvanced` or `SaveVideo`) to the filename-naming nodes, in place, keeping its input and edits. A video takes its name and ID from the still it loads. Each V2 workflow also gets an **ST Folder Queue** node, which queues it once per image in an input folder; it never runs as part of a job. Prompt refreshes apply the shared conversion rule (`prefix_naming.converted_prefix`): the prefix node keeps only its set's `group` and the default layout, with every other field blank (at run time the node takes the stage, label and variant from the queued workflow's path, the character from the input and the engine from the model), and the folder-queue node is added where it is missing. Turning it off restores the standard nodes on the next deploy. |
| `"static": true` | Deploy keeps `_static\` as a standard-node twin of the root: same relative paths, its own input choices, the same prompt updates. A copy whose root workflow was retired is removed; with the switch off, the whole mirror is removed. Changes are backed up first. |

The filename loader, naming node and ST Folder Queue node handle input
identity, output paths and batching; they do not compose or substitute prompt
content. Prompt generation remains server-side. Runtime prompt choices, where
only declared tags are substituted in ComfyUI, are future design work in the
[Workflow V2 prompts prototype plan](../docs/plans/2026-12-22-art-workflow-v2-prompts-prototype.md).

`_static` is generated: `pull` never mirrors it and the root index ignores it.
`deploy --all -w` converts only the sets the workspace is home for; deploy an
accepted set with `--group` as well. Keep hand-made work in `_custom` as usual. Install or
update the node before applying a deploy to a `v2` workspace (deploy stops
otherwise):

```text
bin\comfy-nodes.cmd -w "Sovereign Test"           # preview
bin\comfy-nodes.cmd -w "Sovereign Test" --apply   # copy, backing up changed files; restart ComfyUI
```

The node source is [tools/workflows/sovereign_territories_nodes](../tools/workflows/sovereign_territories_nodes);
the conversion is [v2_workflows.py](../tools/workflows/v2_workflows.py). The
[prototype notes](../tools/workflows/sovereign_territories_nodes/README.md) keep the node
reference and its design history. `inputs reset`, `inputs photos` and
`sync-inputs` also cover `_static` copies and the V2 loader.

### Stage templates

The filename-naming templates are available for manual work and need the
filename-naming node (see above); the generator does not select them.
[ST2_Qwen_Edit_V2.json](_templates/ST2_Qwen_Edit_V2.json) is hand-arranged.
The other `_V2` templates (ST0 Qwen Text, ST1 A Pose, ST3 FireRed, ST4 Qwen Polish, ST6
Match and Reel) are built from their standard masters but keep their own
hand arrangement. `ST0_Qwen_Text_V2` has no image loader: its prefix
node's `filename` input stays unlinked and the node names the render from
the workflow. At most two template versions are active at a time (a
default baseline and one candidate under test); see the
[template versions design](../docs/design/workflow-template-versions.md).
Each `_V2` template is the layout for its engine: the
templates command copies its node positions, sizes, group boxes and canvas
view onto its standard master, and a V2 conversion of a workflow built from
that master takes the whole arrangement (a workflow matching no master falls
back to ST2's placement of the added nodes). Rebuild them after changing a
master or rearranging a `_V2` template (a test fails until you do):

```text
python tools\workflows\v2_workflows.py templates           # preview
python tools\workflows\v2_workflows.py templates --apply   # write
```

A new layout reaches existing workflows only through a rebuild:
`make --rebuild` rebuilds every generated repo workflow from its master
(keeping each input image and workflow id), and `deploy --mode rebuild`
replaces the workspace copies and stage templates, keeping only the
workspace's input image. Hand-made `_custom` workflows are never changed.
Every stage template has its own workflow `id`, so ComfyUI never treats two
templates as one workflow.

A stage template's prefix node needs no field filled in: the node derives
the rest from the path the workflow is saved and queued from (see the
[ST nodes README](../tools/workflows/sovereign_territories_nodes/README.md)).
Explicit stage-template deployment can include them because their
filenames match the normal `ST` template glob.

| Template | Stage | Used by `make --create` |
| --- | --- | --- |
| `ST0_Qwen_Text` | text to image, no reference image (4:5 portrait) | `templates.text` when the source declares `"workflowMode": "text-to-image"` |
| `ST1_Qwen_A_Pose` | A-pose from the source photo | `templates.poses` |
| `ST2_Qwen_Edit` | every edit after the A-pose: hair, motion, armor, scenes | `templates.default` |
| `ST3_FireRed_Final` | FireRed final (the FireRed test engine) | `engines.firered.template` |
| `ST4_Qwen_Polish` | Qwen polish (int8) | `templates.byStage.polish` |
| `ST6_MiniMax_Reel` | MiniMax H3 image to video, 9:16 for Facebook reels (640x1152, still cover-cropped, 8 s, turbo) | `engines.minimax.templates.reel` (the default format) |
| `ST6_MiniMax_Match` | the same, the video keeps the still's shape (944x1104 gives 928x1088) | `engines.minimax.templates.match` |
| `ST2_Ideogram_Edit` | candidate: Ideogram 4.6 edit, magic-prompt rewrite off | not yet (manual testing) |
| `ST2_Qwen21_Edit` | candidate: Qwen Image 2.1 edit, output size follows the input | not yet (manual testing) |
| `ST2_SenseNova_Edit` | candidate: SenseNova U1.6 edit, prompt enhancer off, self-correction on, turbo switch | not yet (manual testing) |

The three candidate masters wrap their model graph in one subgraph that
exposes the prompt and the main switches; the
[candidate-templates plan](../docs/plans/_archive/completed/2026-12-22-art-candidate-templates.md)
owns their testing. `ST2_Qwen21_Edit` is the revived `ST1_Qwen_B_Pose`.
`ST1_Qwen_B_Pose` (Qwen 2.1 A-pose) and `ST2_MageFlow_Edit` were retired to
[`_archive/templates`](_archive/templates) on Dec 22, 2026, followed the same
day by `ST3_Flux_Final` and `ST4_Flux_Polish` (Flux 2 is no longer used)
and the leftover workspace copies of `ST0_FireRed_Text` (removed from the
repo earlier; `ST0_Qwen_Text` is the kept text template);
the next template deploy removes their workspace copies after a backup.
The source card's `template` selects the prompt text template, not the ComfyUI
graph. For new Qwen graphs, source text mode takes priority, then
`templates.byStage` (keyed by workflow stage ID), then the first-shot or
ordinary edit default. Existing graphs are patched in place, not rebuilt
from a master; their selected input image is preserved.

### V3 generated workflows (candidate)

`make --version V3` (also `bin\make.cmd --version V3 --match TEXT`) builds
the candidate version's workflows beside the V2 ones, for every prompt the
V3 standard engine builds (the `versions` record: Qwen21, today the Female
`0_Edit` and `1_Alpha` series). Each is its prompt's master workflow converted to V2 as
deploy converts it, upgraded to V3 by the shared ST Upgrade rule, laid out
as its `_V3` template and stamped with its art set (`extra.st_set`) and its
hero's colour-token values (`extra.st_tokens`, which ST Adaptations uses to
fill a swapped outfit), so the
generator, deploy and ST Upgrade give the same graph. Names are the AT30
short names, free of hero, engine and version words
(`Female_Qwen21_Edit_Pose_Relaxed_Front` becomes `Pose_Relaxed_Front`); the
output files still name the engine, which the prefix node reads from the
model. Short names repeat across heroes and engine copies, so V3 workflows
are kept by path, under
`workflows/_v3/<set>/<Hero>/<source folders>/<engine folders>/<short>.json`:
the V3 standard engine sits in the main folder and any other engine in its
own. A second run changes nothing; an existing file keeps its input image.
Workflows in one folder whose prompts differ only by a published pose (the
rest of the graph equal, except the pose's own first negative-prompt line,
which ST Adaptations swaps with the pose) collapse into one
named by their common words, such as `pose/Pose.json`. It holds the pose
the set's cards use most, ST Adaptations offers the others, and make
removes the old copies. Outfits collapse the same way across their type
folder: the poses and outfits of `1_Alpha/4_Outfits/dresses/*/` become
`dresses/Dresses.json`, holding the type's first outfit in catalogue
order. A type outlier is named by the labelled line that differs
(`gowns/Gowns_Body.json`), and re-posed copies beside a base that keeps
its pose get `_Pose` (`3_Footwear/heels/Heels_Pose.json`); the rules are
in the [slot design](../docs/design/art-prompt-slots.md#wearing-slot-phase-1b-pilot-january-1).
A `--match` run that picks only some of a group's
members rebuilds them as copies; the next full run retires them again.

`deploy --version V3` (also `bin\deploy.cmd --version V3 --group G -w "WS"`)
copies them into each home (or `-w`) workspace flagged `"v2"`, beside their
V2 twins: the same workspace folder the V2 Qwen workflow uses, then the V3
engine folders (`female/0_Edit/background/Background.json` next to
`Female_Qwen_Edit_Background.json`). There is no `V3` folder; the
ST panels tell the versions apart by the `extra.st_version` stamp. New files
are added; an existing file that differs is reported and kept, so a copy
tested by hand survives, unless `--mode rebuild` (keeps its input image,
backed up first) or `--mode overwrite`. A workflow `make` no longer
generates (such as the pose copies collapsed into `pose/Pose.json`) is backed
up and removed when it is stamped V3 with an art set; `_custom`, `zz_` and
unstamped files are never touched, and a filtered run never retires the
siblings it left out. V2 deploy and status leave V3 files
alone, and status does not count repeated V3 short names as duplicates. Close
the workflows' open ComfyUI tabs first and reload the list afterwards
([template versions design](../docs/design/workflow-template-versions.md)).

```text
python tools\workflows\comfy_workflows.py make --version V3 --create           # preview
python tools\workflows\comfy_workflows.py make --version V3 --create --apply   # write
python tools\workflows\comfy_workflows.py deploy --version V3 --group sovereign-females -w "Sovereign Test"           # preview
python tools\workflows\comfy_workflows.py deploy --version V3 --group sovereign-females -w "Sovereign Test" --apply   # write
```

### FireRed engine

FireRed is pre-generated only for the workflow phases listed in
`engines.firered.phases`: `edit` (the `0_Edit` series, where every engine is
pre-generated so its nodes can be opened and `_custom` or `_curated` copies
saved) and `final` (FireRed is the only `final` engine; Qwen has no `final`
phase). Since December 29, 2026, `alpha` and `scene` (and every other
phase) get no FireRed workflow: the ST tabs compose FireRed at queue time
from the Qwen workflow instead (see Engine choices per workspace).
`polish`, `brand` and `card` are Qwen only (FireRed card and brand graphs
were retired December 9; FireRed has no text-to-image graph). The
`6_Finish` source folder contains both `polish` and `final`.
`make --prune` (which `refresh` passes) deletes generated repository
workflows of the engines it makes, within its filters, that no source and
engine phase builds any more; deploy then removes their installed copies
after a backup ("no source defines it any more"), never touching `_custom`
or `zz_` copies. FireRed workflows are
generated next to the Qwen ones in `workflows/<set>/<Hero>/`
(tracked in git since December 8, 2026; they were in an ignored `.test/firered` folder before), named `<Hero>_FireRed_<Stage>_<Name>.json`, from the template in `workspaces.json` under `engines`. They carry the
positive prompt only and read the same input images as their Qwen twins (until you pick another image in ComfyUI), and they deploy by the same
routing, one `firered/` folder below the Qwen ones (see Engine folders). `--engine qwen|firered` limits any command to one engine. FireRed workflows default to **turbo** (`engines.firered.turbo`;
untick the switch on one workflow for a slow run) and the engine adds a real-then-magic effects instruction to the prompt
(`engines.firered.fx`, added to every FireRed scene).

```bash
python tools/workflows/comfy_workflows.py make --group drakn-sisters --engine firered --create --prune --apply
python tools/workflows/comfy_workflows.py deploy --hero Drakness --engine firered --dry-run
# FireRed for every 0_Edit step of every hero (what `setup` then deploys):
python tools/workflows/comfy_workflows.py make --engine firered --stage edit --create --apply
# FireRed versions of just the pose edits of one set (a regex needs a trailing $):
python tools/workflows/comfy_workflows.py make --engine firered --group drakn-sisters --stage edit --match "Edit_Pose_[A-Za-z_]*$" --create --apply
```

FireRed carries the positive prompt only, so the negative terms in a card do not apply to it; word the removal in the positive prompt. How the stages feed
each other (bare, A-pose with an underlayer, outfit, scene) is in [docs/art/tutorial-art.md](../docs/art/tutorial-art.md#the-image-chain-from-bare-skin-to-scene).

### Folders inside a workspace

A new workflow is saved in the workspace under its source folders, hero first and then the pipeline phase, never under a render subsection: `<hero>/<phase>/...` in every shared workspace (`draknara/1_Alpha/2_Bare/`, `draknara/4_Wardrobe/armor/wardrobe/`, `draknara/5_Scenes/themes/`), and `<phase>/...` in a single-hero workspace such as `Drakness`. Only the render prefix adds a subsection.

**Engine folders.** Qwen workflows and renders use the source folders directly. Every other image engine listed in `source_naming.ENGINE_FOLDERS` (FireRed and the candidate engines below) adds its own folder after them, in both the workspace and the render prefix: `draknara/5_Scenes/themes/firered/`, with any render subsection below it (`.../themes/firered/Variant-3G/`). A deploy moves an existing workflow into its engine folder and updates its prefix; renders made before the move stay where they are, and lookups by filename still find them. A new image engine gets an `ENGINE_FOLDERS` entry. MiniMax video has no engine folder, because the `7_Video` folders hold nothing else.

**Candidate engines.** `qwen21` (Qwen Image 2.1), `ideogram` (Ideogram 4.6, positive prompt only) and `sensenova` (SenseNova U1.6) are built from their `ST2_*_Edit` masters for the phases and heroes listed under `engines` in `workspaces.json`: today the Female `0_Edit` series only (`Female_Ideogram_Edit_Cleanup` in `female/0_Edit/cleanup/ideogram/`), to compare each model with Qwen on the same prompts. An engine that is not configured builds nothing. A new candidate workflow starts from its Qwen twin's input image. `engines.<engine>.workspaces` limits deploy to Sovereign Test, so a group deploy does not put them in Sovereign Females:

```bat
bin\make.cmd --engine ideogram --create --apply
bin\deploy.cmd -w "Sovereign Test" --hero Female --engine ideogram
```

`refresh` with no `--engine` also makes, deploys and checks every configured candidate engine, but only for groups that have its workflows; `--engine qwen21` (etc.) narrows it to one. `make --engine both` covers Qwen and FireRed only.

**Engine choices per workspace.** `engineChoices` says which engines a workspace pre-generates (deploys), and which the ST Queue tab and `bin\batch-queue.cmd` offer and tick by default; `byStage` overrides any of the three for one stage. It can be set at the top level (every workspace) and under `workspaces.<ws>`; each key takes the strongest setting: the workspace's stage, the workspace, the top-level stage, then the top level. Unset, everything is pre-generated, offered and ticked. `qwen` is always pre-generated. An engine may be offered without being pre-generated where it can be composed at queue time; otherwise only where it is pre-generated. When no pre-selected engine has workflows under the chosen folders, Qwen is ticked.
Current values: Qwen is pre-selected everywhere, and Qwen 2.1 for Sovereign Test's `edit` stage (the only place it exists); every engine stays offered. Deploy writes the resolved choices (with the composition rules below) to the install's `ComfyUI/user/default/st-engine-choices.json`, which the tabs read; edit `workspaces.json`, not that file:

```json
"engineChoices": {"preselect": ["qwen"], "byStage": {"scene": {"offer": ["qwen", "firered"]}}}
```

**Queue-time composition.** An image engine with one stage template (`engines.<engine>.template`) is composable in every install, since templates are deployed everywhere: FireRed, Qwen 2.1, Ideogram and SenseNova. `engines.<engine>.workspaces` limits only the pre-generated copies deploy installs. Where an offered composable engine has no installed copy of a Qwen workflow, ST Queue and `bin\batch-queue.cmd` list the copy at the place it would be installed (`<folder>/<engine>/<Hero>_<Engine>_<rest>.json`, marked `*` in the preview).
At queue time the tab builds it from the Qwen workflow and the install's `_templates` copy of the engine template, as the generator does: the same prompts (FireRed's Signature environment and effects paragraph included), output name in the engine folder, denoise, input image, the workspace's size and a random seed. A V2 job's prefix node is the source's, converted by the shared rule (a generated workflow keeps its set's group, a hand-made one takes the workspace's); the job's path stamp names the source workflow, so the stage, label and variant are the source's, and only the engine field is set (never saved). An installed (pre-generated) copy always wins.
**Hand-made workflows** (any name, for example in `_custom`) compose too. Their copy is listed as `<folder>/<engine>/<name>_<Engine>.json`. A V2 one's output follows the shared rule like any other (its `_` folder and every folder below it are the stage); a standard one's literal save prefix (or a generated Qwen workflow whose save prefix was renamed by hand) gets the engine folder and word. Older prefix nodes (4 or 8 fields) are brought up to today's fields. A workflow with no prompt subgraph, save node and image loader is reported rather than guessed.
**Every output names its engine.** A workflow queued as it is (installed or open) whose prefix node has a blank engine field, as every regenerated or converted one has, gets the engine its diffusion model runs, so its output lands in an `{engine}` folder like every other engine's. The engine is told from the model by `engines.<engine>.models` in `workspaces.json`: model-name parts such as `qwen_image_edit` or `qwen_image_2.1`, the longest match winning. Deploy publishes them with the engine choices; a new engine needs only its `engines` entry (with `models`) and its template. Logic: `graphEngine` in `web/compose.js` and `prompt_engine` in the node's `naming.py`.
`tools/workflows/test_batch_queue.py` checks composed jobs against the generated engine workflows. One known difference: where a Qwen scene is its folder's base render (no subsection), the generated engine copy adds one and the composed copy does not.

**ST Queue tab.** The sidebar tab queues workflow × input image × run jobs through a reused `ST Queue` workflow tab (stay on it while it queues; one queueing pass at a time) and uses the engine choices and composition above. It replaced the separate ST Batch tab (SC11, December 31). It lists the input images first, with a line showing what is selected (`(all categories)`, also caught by a Shift+click range from the top, covers every folder), and its preview and confirm give the image count per folder. **Workflows from** offers three options, and the browser remembers the last one: *The open workflow*, *Chosen workflows* (picked while browsing folders; picks in other folders stay chosen, with a count and a Clear button) and *Folders* (every workflow under the chosen folders, subfolders included; the button reads "Queue all"). `bin\batch-queue.cmd --apply` hands its batch to this tab as a folders selection. Choices are kept while another sidebar tab is open.
For the open and chosen workflows, an engine's copy and its Qwen workflow are one pick, and the engine boxes choose the copies. The open workflow is queued as it is, unsaved edits included. When it is a Qwen workflow with unsaved edits, the composable engines are composed from the open graph (an installed copy would lack the edits); a workflow never saved is queued alone. The preview names how each job is built.
**Templates** (a list in the tab) adds any `ST*` template in the install's `_templates`, with or without the engine boxes. A version other than V2 becomes part of the engine name (`ST2_Qwen_Edit_V3` gives folder `qwen_v3` and file `..._Qwen_V3_...`); unsuffixed masters are listed only when they have no suffixed twin, and stock `image_*` downloads are not listed. Each template is composed from the selected Qwen workflows (Folders: every installed Qwen workflow under the chosen folders) as above; a template that cannot be composed (video, text) or a workflow that is not installed is reported as skipped. Logic: `web/templates.js`.
Composition needs the ComfyUI server's filename node to have the `engine` field. A ComfyUI started before that node was installed rejects `{engine}` in the prefix, so the tabs skip composed jobs with a restart message. Restart it before saving any workflow or template: saving against the old node drops the engine and variant fields from the saved file. Logic: `sovereign_territories_nodes/web/single_queue.js` (tested by `single_queue.test.mjs`); the shared queueing is in `web/queue_common.js`.
While the tab queues, its sidebar icon counts down the jobs still to queue. **Follow finished jobs** (a box in the tab, on by default, remembered by the browser) loads each job as it finishes into an `ST Live` workflow tab with its saved images, compare and resolved prefix values. It works from any browser session, because it reacts to ComfyUI's queue-change events (sent to every session) and reads the newest job from `/history`; a job's own start and image events reach only the session that queued it. It only takes over the canvas while `ST Live` or `ST Queue` is the open tab, never while you edit another workflow or while jobs are being queued, and it starts once ST Jobs loads, so the queue tabs need not be opened.

The view list beside it frames each job: **Images and prefix** (default; the input, output, compare, prefix and resolved-values nodes, placed beside the open sidebar), **Fit whole graph**, or **Workflow's saved view**. ST Queue frames the workflow it is queueing the same way. **Show last finished** and **Show running job** open them on demand. Only jobs queued from a browser carry the graph to show (`/sovereign/running_workflow`; a ComfyUI not yet restarted for that route is read from its own `/queue` instead).
**ST Jobs** shows the queue summary; its icon carries the number of jobs running and waiting (ComfyUI's own count, not the 200-item job history cap). While open it refreshes when ComfyUI reports a queue change or a finished job, with a 30-second fallback poll, and ends with the next 5 waiting jobs. A ComfyUI started before ST Jobs was installed shows a light summary without that list until it restarts.
The phases follow the pipeline in order:

| Phase folder | Holds |
| --- | --- |
| `1_Alpha` | `1_Prime` (including `ordered`), `2_Bare` (including `preserve` and first-shot bases), `3_Footwear/barefoot` and `heels`, and `4_Outfits` (including `celestial/core`, `plate`, `suit` and `covered`): creates her likeness and tests reference outfits; Prime, Footwear, `2_Studies` and `3_Layers` are optional validation steps (see `docs/art/tutorial-art.md`) |
| `2_Studies` | `head` (close-ups, views), `hair`, `body` (turnaround views), `motions` (point-in-time motion tests) |
| `3_Layers` | the underlayer tests: `base`, `bikini`, `lingerie`, `swimwear`, `athletic`, `one-piece`, `backless` |
| `4_Wardrobe` | `clothing`, `armor`, `showcase` |
| `5_Scenes` | `signature`, `glamour`, `story`, `themes` |
| `6_Finish` | `polish` (Qwen detail pass) and `final` (FireRed look); both use the shared downstream placeholder until you choose an image; upscale is not built yet |
| `7_Video` | animation of a finished image |

These are the repository's target routes. Existing workspace copies and
captured shots are not moved by source reorganization. Preview regeneration
and deployment separately, preserve selected inputs, and review old
workspace copies before any cleanup. Angelica's Bare preserve workflow now
uses the `Bare_Preserve` name; existing selected image filenames remain
unchanged until deliberately replaced.

The card folders, the prompts and the ComfyUI output all use these phase folders (`art_layout.phase_path` maps a stage and family to its phase, `parse_dirs` goes back). The SaveImage prefix keeps the prompt's existing folder and workflow name; when a folder contains multiple workflows, one base keeps the folder (the workflow with no words after the siblings' shared start, or else the one named after the folder) and every other workflow gets a flat subsection of all its remaining words (`Variant-3G`, `Ball-Gown`), so each render folder holds one workflow. Numeric `nQ...` aliases are normalized by pattern rather than per-alias lookup. The subsection affects only the output path, not prompt or workflow filenames or workspace placement; new directory components and suffix aliases do not require a generator lookup-table update.
ComfyUI shows these as folders.
Deploy moves misplaced generated files into them and removes folders it
empties. Custom `_custom` paths stay exactly where the operator saved them;
restore uses that same `_custom`-relative path. Staged scenes
(`Scene_Staged_*`) are built and kept in the repo but only added to a
workspace with `deploy --include staged`.

#### Updating existing motion installations

The repository now places motion workflows and new output prefixes in
`2_Studies/motions`; existing installations are not changed automatically.
On Nov 25, the available Sovereign Females, Angel Primes, Drakn Sisters and
Drakness home workflows were patched and tidied using this procedure. The
planned Sovereign Males home remains unavailable.
Review and preserve any manually edited generated workflows before deploying:
patch mode keeps the selected input but replaces prompt values and may align
size or seed controls. Use workspace-local backups and verify each receipt.
For each affected group (`sovereign-females`, `angel-primes`, `drakn-sisters`),
preview first, then repeat without `--dry-run` only when the changes are wanted:

```text
cmd /c bin\deploy.cmd --group sovereign-females --stage motion --dry-run
```

The same deploy moves that group's generated workflows to their new
folders; a filtered deploy removes only folders it empties and reports
destination duplicates instead of overwriting them.
Reload the workflow list.
Manual `zz_` work, existing images and frozen receipts are not migrated.
Planned or unavailable workspaces are skipped and need the same steps when
installed. The old Male copies, including six motion graphs, were retired
from Angel Primes with verified local backups; their Male home is still planned.
Do not use whole-workspace setup as a substitute without reviewing its other
actions.

### Default incoming images

Generated workflows use a deliberately small default rule:

- Folder-defined first shots (`1_Alpha/1_Prime` and
  `1_Alpha/2_Bare/base|neutral`) load the hero's original photo from `photos`.
- Every other image workflow starts with one per-hero placeholder:
  `<Hero>_Qwen_Alpha_2_Bare_00001_.png` when a source exists in `2_Bare`,
  otherwise `<Hero>_Qwen_Alpha_1_Prime_00001_.png`. The `_00001_` suffix is
  the tool's "not chosen yet" sentinel, not a required image or inferred
  image history.
- The explicit `SovereignTerritories_Collage_00001_.png` assignment remains
  for the Sovereign Territories brand workflow. It is not part of the generic
  placeholder rule.

The hero photo is the only per-hero image default; `inputRoles` and generated
per-stage image maps are gone. Pick actual downstream images in ComfyUI.
Generation and deploy preserve the Load Image value in an existing workflow;
only a newly created workflow receives the default above. `inputs reset`
restores defaults, stops if it finds an unrecorded workspace choice unless
`--force` is used, and backs up changed workspace workflows before replacing
them. Synthetic placeholder names are not copied as if they were real files;
real photos and the assigned collage can be copied into a workspace input
folder when missing.

Alpha pose variants request their selected view rather than requiring the
input to have that pose. Choose a suitable source photo or earlier image in
the Load Image node. Defaults do not guarantee identity, pose or result.
Rendering remains an operator choice; denoise comes from the template or
card ([Denoise defaults](#denoise-defaults)). See
[Alpha studio pose options](../data/art/README.md#alpha-studio-pose-options).

```bash
python tools/workflows/comfy_workflows.py inputs reset --hero Drakness --dry-run  # preview repo/workspace defaults; real images may be copied when missing
python tools/workflows/comfy_workflows.py inputs reset --hero Drakness --apply    # apply explicitly; changed workspace workflows are backed up
```

During a session you can point a workflow at any other image. To keep a
workflow-specific choice, save the workflow under `_custom\Shots\`.

**Choosing the original photo.** Update the photo library's `photos` entry
with `inputs set`; later-stage selections are not stored as role mappings:

```bash
python tools/workflows/comfy_workflows.py inputs set Seraphine --photo my_photo.png --apply
python tools/workflows/comfy_workflows.py inputs reset --hero Seraphine --dry-run
```

`status` reports `inputs-changed` for generated Qwen workflows whose actual
image choices differ from the configured photo or shared placeholder
(`_00001_` placeholders and images named for another hero are ignored).
`inputs reset` stops rather than silently undoing such a choice; `--force`
overrides it with a workspace backup. `inputs set` supports only
`--photo [--flow]`; `--prime`, `--bare`, `--apose`, `--heels`, `--scene`
and `--polish` are retired.

The **original photos** come from the library that `bin\originals.cmd` keeps (names follow the folder, scaled to 944x1104, see [docs/art/original-photos.md](../docs/art/original-photos.md)). When it renames a photo you had chosen, `inputs photos`
(run by `originals` itself) finds it again by its id and re-points `photos` in `workspaces.json`, the generated workflows that load it (a changed workspace file is backed up) and the workspaces' input folders; a photo whose original
moved to another hero's folder or was removed is reported, not guessed (`--dry-run` previews).
Retire the temporary `Alpha_2_Bare_Skin` shots once `Alpha_2_Bare_Figure` is tuned.

**Angel Primes.** The `Angel Primes` workspace is one tree for a whole test deck: `female/<Hero>/<phase>/...`, `male/<Hero>/<phase>/...`, and later `pets/`, `units/`, `buildings/`, `equipment/`, `tactics/` and `workers/`
(the divisions in `data/art/_settings/groups.json`; the repo copies of the workflows stay flat per hero). The twenty angels use the same input-default rule. Their original photo is expected as `<slug>_photo_944x1104.png` (`seraphine_photo_944x1104.png`, `auriel_photo_944x1104.png` ...) in the
`Angel Primes` input folder, already padded to the standard size; change a name with `inputs set Seraphine --photo <file>`. Male angels without a Barefoot or Heels phase use the shared Alpha 2 Bare placeholder when that source exists; their actual later image is still chosen manually. The ten women's photos are the `various_image_...` files you chose in ComfyUI, pulled into `photos`.
Angelica and Angelo follow the same Phase 1 and Phase 2 as every other angel (Alpha 1 Prime, 2 Bare, 3 Footwear and the 2b experiments for her; Prime and Bare for him; heads, views, body views and hair for both);
their old single `X_Pose` workflow was retired (its photo went into `photos`, and the file is in `workflows/_archive/legacy-x-pose/`). The workspace is `active`; a clone of another install is cleaned with `deploy --all -w "Angel Primes"` (preview first).

**Alpha test sets.** Generic Female's configured home is Sovereign Females;
Male remains in Angel Primes. Their repository prompt paths still live under
`prompts/angel-primes/alpha/<Hero>/`, and generated output prefixes still
contain `angel-primes` pending a reviewed transition. Existing workspace
copies have not been moved or removed. Once Female's revised set is published,
select the intended photo in its Sovereign Females workflow; verify the actual
input root before use. Registration alone does not publish revised workflows.

**Standard size (Oct 2026, provisional).** `standardSize` in `workspaces.json` is `[944, 1104]`: every original is scaled to fit and padded (not cropped) to that size
before a folder-defined first shot. Later-stage images are selected manually and may be prepared separately; there are no per-stage image defaults. 944x1104 is one of the Kontext scaler's buckets, so the Qwen
templates pass it through unchanged; FireRed resizes to 1 MP (947x1107) and the VAE trims it back.
A workspace may set its own `standardSize` (Sovereign Test uses 1248x1664 with its own `imageLibraries`). A machine that should stay at
another size, for example a lighter ComfyUI machine at 944x1104, records it in the git-ignored `data\config\machine-tuning.local.json`
with `bin\machine-tuning.cmd size --standard-size 944x1104 --image-library <Universe> ... --apply`. On that machine deploy, `sync-inputs`,
status and new Universes use that size and those Universes for every workspace; `make` and the tracked repository workflows keep the shared size.
The reset sequence for a hero:

```bash
python tools/workflows/comfy_workflows.py inputs set Draknara --photo Draknara_Photo_944x1104.png --apply
python tools/workflows/comfy_workflows.py inputs reset --hero Draknara --dry-run   # then with --apply; real selected images may be copied from output folders
```

`inputs set` changes only the photo (plus an optional alternate `--flow`);
with `--dry-run` it prints and writes nothing. Workflows in `_custom` are
never reset.

`bin\sync-inputs.cmd` (preview; `--apply` copies) puts every real image referenced by a deployed workflow into that workspace's input folder when it is missing. It changes no workflow or setting, so an operator-selected image stays selected. Synthetic placeholder names are reported as "not chosen yet", not as missing images.
Run it after `make --create` and `deploy` when ComfyUI says an image is missing; the photo-library `library_sync` runs it as step 8. `refresh` no longer runs it (copying run inputs belongs to execution). Known placeholder names (`..._00000.png` and `Alpha_1_Prime`/`Alpha_2_Bare` `..._00001_.png`) are counted as "not chosen yet", not missing; other unresolved images are listed as NOT FOUND.

### Seeds

Every generated workflow draws a new seed on each run (`control_after_generate` = randomize), in the Qwen, FireRed, Flux and MiniMax templates alike. `make` sets randomize on every generated workflow it builds or refreshes, and `deploy` does the same on the workspace copies (the seed value, prompt and input stay). Custom workflows in `_custom` keep their seeds and settings. `tools/workflows/test_comfy_workflows.py` fails if a template ships with a fixed seed.

### Image size (templates)

Stills keep the standard size (`standardSize` in `workspaces.json`, 944x1104) until the final upscale. Qwen snaps 944x1104 to itself (`FluxKontextImageScale`); FireRed and Flux rescale to a total number of pixels. ComfyUI counts a megapixel as 1024 x 1024, so the old value 1.0 turned 944x1104 into 947x1107; it is now 0.993896, which gives exactly 944x1104.
`python tools/workflows/align_templates.py --apply` sets that in the repo templates, `make` applies it to every edit workflow it builds or refreshes, and `deploy` applies it to the workflows a workspace holds (prompt, seed and input untouched, a backup first).
`tools/workflows/test_templates.py` fails if a template pulled back from a workspace undoes it. Text-to-image templates (1024x1280, 4:5) take their size from each prompt's `Size:` line. Video clips are sized by the `ST6_MiniMax_Reel` and `ST6_MiniMax_Match` templates themselves (the card's `format` picks one; see [docs/art/tutorial-video.md](../docs/art/tutorial-video.md)), and their length comes from the animation card.

### Denoise defaults

A generated workflow's denoise is the high end of the `Denoise ~lo-hi.` line in its prompt header (`denoise.pick` in `workspaces.json`). That line is the stage
template's default (`data/art/_templates/**/*.txt`); a card's optional `"denoise": "~lo-hi"` replaces it for that card only, and a template without a line gets
`denoise.default` (0.9). Prime cards override to `~1.0` (a full generation from the original photo); everything after Prime defaults to 0.9 unless its template says
otherwise. To change a whole stage, edit the template's one line; to change one workflow family, set the card's `denoise`. Then regenerate the prompts and run `make`
and `deploy` (for example `bin\refresh.cmd` then `bin\deploy.cmd`): both set the generated value on existing workflows and workspace copies, leaving their prompt
inputs, seeds and chosen images alone. A value tuned in ComfyUI on a generated workflow is overwritten on the next refresh; keep hand-tuned work in a `_custom`
workflow, which deployment never touches. Since Dec 2026 this replaces the create-only default, the `golden` rule and the `{{DENOISE_HINT}}` table.
The tuning rules are in [docs/art/comfyui-art-pipeline.md](../docs/art/comfyui-art-pipeline.md#denoise-is-the-key-lever).

### Custom workflows (_custom)

Save hand-tuned workflows under the workspace's `_custom\<Kind>\` folder,
where Kind groups them (`Curated`, `Shots`, `Snaps` or any other name), and
nest freely below it. The filename does not need a hero, tag or
generated-name pattern; curated files keep a `Curated_` prefix so their
basenames never clash with generated workflows. Root-level loose workflows
are personal scratch, not pull candidates.

`_custom\<Workspace>\Snaps` is a Kind name for hand-saved workflows kept
as they are. It is not the planned `0_Edit/_snap` folder, which holds a
panel combination to be turned into a pre-generated `data/art` preset and
then removed (see [art prompt slots](../docs/design/art-prompt-slots.md)).

A `zz_` folder is treated as hand-made scratch: never generated, deployed,
pulled, moved or removed. The `zz_` migration was retired on December 23,
once no workspace had one; use `_custom` for anything worth keeping.
`deploy --all -w "Workspace" --prune-customs` moves any `_custom` file the
repo mirror no longer has to `.sovereign\retired\custom-<stamp>\` in that
workspace (moved, never deleted). The repo mirror is the master: prune it in Git, deploy with
`--prune-customs`, then pull. On another machine, deploy before the first
pull, otherwise there is nothing in `_custom` to mirror.

`bin\pull.cmd` mirrors all installed active workspaces; add `-w "Workspace"`
or `--match TEXT` to narrow by `_custom`-relative path. Preview with
`--dry-run` first. Each copy goes to
`workflows/_custom/<Workspace>/<unchanged _custom-relative path>`. Different
workspaces may keep different graphs under the same name without conflicts.
No hero mappings or filename prefixes are added.

Pull changes only Save output directories to
`_custom/<Workspace>/<_custom-relative parent>/<existing filename part>`,
including supported Save nodes inside subgraphs. It keeps filenames, input
images, seeds and all other graph settings. Before changing a workspace copy,
it makes a verified workspace-local backup with a receipt; it never falls
back to the photo-library backup root. Existing rendered files are not moved.

Deleting a workspace custom file removes its repository mirror on the next
selected pull; commit first if you want Git history to retain that version.
An offline or inactive workspace is skipped, never interpreted as an empty
mirror. `status` reports `custom`, `custom-new`, `custom-changed` and
`custom-repo-only` for the whole workspace, alongside generated counts.

`deploy --all -w "Workspace"` restores missing custom files to the same
`_custom`-relative path. Differing workspace copies always win, even with
generated overwrite mode; pull them to save their edits. Custom files never
route to a different home/accepting workspace. For customs without generated
updates, use `deploy --include custom -w "Workspace"`.

The old `_curated`, `_test` and `_shots` repository stores are retired after
the selected migration verifies coverage. Unmatched old versions are retained
byte-for-byte in `_custom/_archive/legacy-stores/`, not deployed automatically.
Generated workflows are never pulled back as masters; turn a hand edit into
a custom workflow by saving it under `_custom`, or fix its source/template.

### Video (MiniMax)

`data/animation/_sets/<group>/[<division>/]<slug>/7_Video/<family>/<slug>-video-<name>.json` cards turn a finished image into a short video prompt. A card names the hero,
the source (`artCard` for art we generated, so the intro is summarised from what we asked for, or `describe` for any outside
image), a look, and a list of `actions`. Each action becomes its own `Motion:` or `Scene:` block with a time range, joined to
the one before by a transition (`flow`, `blend`, `settle`, `hold`, `cut`, or any sentence you type). An action is a reusable
piece (`motion`, `scene`), literal text (a plain string or `beat`), and can carry `with` (things that happen together).

```bash
python tools/generators/gen_animation.py                                   # cards -> prompts/<group>/<Hero>/7_Video/<family>/
python tools/workflows/comfy_workflows.py make --engine minimax --create --apply  # prompts -> workflows/<set>/<Hero>/ (ST6 template, tracked in git)
python tools/workflows/comfy_workflows.py deploy --hero Drakness --engine minimax --apply
```

A card sits beside the art it animates, exactly as art cards do: the same hero folder, then `7_Video/` and that art's `5_Scenes` family (`poses` for an Alpha pose). The folder and file name decide the prompt and workflow (`drakness/7_Video/glamour/drakness-video-staged-enchanted-evening.json` -> `Drakness_Video_StagedEnchantedEvening`); cards have no `output` field. The SaveVideo prefix gets the same per-file subsection folder as art (`.../7_Video/glamour/StagedEnchantedEvening/`).

### Working on one sister: Drakness beside Drakn Sisters

Generated-workflow commands take `--stage` (a prompt folder or `studio`/`scene`
class), `--match` and `--dry-run`. Custom pull uses workspace/path filters, not hero/stage
inference. `deploy` copies to every home workspace of the hero, or the
workspace named with `-w`.

```bash
# put one sister's scenes in her workspaces (Drakn Sisters and, for Drakness, her own), keeping what is there
python tools/workflows/comfy_workflows.py deploy --hero Drakness --stage scene --mode new --dry-run
# put a temporary copy of her videos where promotional media is kept, then remove it when done
python tools/workflows/comfy_workflows.py deploy --hero Drakness --stage video -w "Sovereign Territories" --dry-run
python tools/workflows/comfy_workflows.py deploy --all -w "Sovereign Territories" --dry-run
```

## The loop

1. `bin\refresh.cmd [HERO|GROUP] [--stage S] [--engine E]` regenerates changed prompts, creates or refreshes repo workflows and deploys them to selected active homes. With no target it refreshes every source and active home (about 9 minutes when little changed). It re-checks only the workspace/engine scopes its deploy changed. When you know what you edited, a target, `--stage` or `--engine` narrows every phase and is much faster, for example `bin\refresh.cmd Drakness --stage alpha` (about 1.5 minutes).
2. Run and refine there. Change the input image, seed or prompts as needed. Save a render-specific tuning under `_custom\Shots\` or a hand-written one under `_custom\Curated\`; both are guarded.
3. `bin\pull.cmd -w "Workspace"` mirrors its `_custom` folder without renaming anything. Fix the art JSON, regenerate and redeploy: generated workflows follow
   the new prompts, and the hand-made ones stay as they are.
4. Need the set somewhere else for a while (reels, feeds, a scene next to the art)? `publish HERO "Workspace"` puts a copy there if that workspace accepts it; `deploy.cmd --all -w "Workspace"` removes it when you are done.

If a destination workspace is not active or its install does not exist, the workflow is left where it is (skipped, with a message).

## Scripts

Run these from a terminal, or double-click `bin\menu.cmd`. `bin\help.cmd` lists them all.

```text
bin\refresh.cmd                             all sources and eligible active homes
bin\refresh.cmd Drakness --dry-run          prompt generation writes; workflow/deploy phases preview
bin\refresh.cmd --group drakn-sisters       selected set, all engines
bin\deploy.cmd HERO [STAGE]              deploy to the hero's home workspace(s)
bin\deploy.cmd HERO [STAGE] -w "Workspace"  a temporary copy in a workspace that accepts the set
bin\deploy.cmd --all -w "Workspace"       home sets, templates, missing customs; generated leftovers removed
bin\pull.cmd [-w "Workspace"]            mirror the _custom folder; --dry-run previews
bin\status.cmd [--check] [--backup RUN --workspace "Workspace"] | inputs.cmd
bin\prompts.cmd [--group G] [--slug H] [--stage S] [--dry-run] | validate.cmd | check.cmd | audit.cmd | extract-literals.cmd
```

Add `--dry-run` to preview the lower-level workflow and workspace operations.
The composite `refresh.cmd --dry-run` still writes generated prompts; use
`prompts.cmd --dry-run` for a no-write prompt preview. The tool behind the
lower-level workflow commands is `tools/workflows/comfy_workflows.py`; its
tests (`python tools/workflows/test_comfy_workflows.py`) pin the homes, the
`accepts` rule and the custom guards.

## Rules worth knowing

- **Deploy needs a filter** (hero, group, stage or match), or `--all`. A set with no home workspace stops the command, and a workspace given with `-w` must be home for the set or accept it.
- **Deploy keeps your tuning.** An existing workflow only gets its positive prompt, negative prompt and filename prefix
  updated; input image, seed and toggles stay. `--mode overwrite` replaces the whole file; `--mode rebuild` replaces it too
  (with the stage templates) but keeps the workspace's input image. Hand-made `_custom` items are never touched either way.
- **Workspace backups (decided November 24; default since December 23):**
  every workflow change a command makes in a workspace (deploy updates and
  removals, pull, `nodes`, `inputs`) first saves the file under that
  workspace's own `<workspace install>/.sovereign/workflow-backups/<run>/`,
  outside the active workflow tree, with source paths and SHA-256 hashes in a
  receipt. `<install>/.sovereign` is the workspace's home for backups and
  retired items (`retired/`); workflow backups never go to a photo library or
  Universe `_backup`, which belongs to the photo library. The run path is
  printed in the preview and apply; apply has its own run ID. Unchanged
  overwrite targets are not copied again. Each new run first prunes that
  workspace's runs older than 7 days, always keeping its newest earlier run;
  `bin\prune-backups.cmd` does the same on demand (`--keep-days N`, preview
  unless `--apply`). `--workspace-backups` is still accepted and does nothing.
- Preview the workspace backup destination and workflow changes
  with `bin\deploy.cmd HERO -w "Workspace" --dry-run`.
  After an authorized apply that updates files, verify its printed run ID with
  `bin\status.cmd --workspace "Workspace" --backup RUN`. The check is read-only;
  it verifies receipt paths and backup hashes, not a restore or visual result.
  Preview and review exact changes before applying.
- **Input images:** new workflows read the A-pose the hero's other workflows already use (`inputs`). Pin one in
  `workspaces.json` under `inputs` once you choose a golden pose.
- **Stage templates:** `deploy --templates` puts the `ST?_` templates in the workspace's `_templates` folder (by default the
  workspace flagged `"templates": true`, Sovereign Territories; `-w` picks another). It also moves copies an older deploy left
  in the root into `_templates`, removes (after a backup) any template retired to `workflows/_archive/templates`, and sends the
  `_V2` templates only to `"v2": true` workspaces. They are the only templates: `make --create` clones
  them (`templates` and `engines` in `workspaces.json`), so tune one there, `pull --only templates` it back, and every new workflow follows.
  A hand-arranged `_V2` template keeps its node positions, sizes and group boxes when `v2_workflows.py templates` rebuilds it.
- **`X_*` files are never mirrored** (`exclude` in `workspaces.json`, plus `.gitignore`).
- `pull -w <Workspace>` mirrors its `_custom` folder, Drakness included;
  no workspace has a hero-name pull rule. A `"pushOnly": true` workspace
  is the one exception: it receives nodes, templates and accepted sets, but
  `pull` skips it and refuses it by name (templates and `_custom` alike),
  and `--prune-customs` never retires its `_custom` files.
- **Installs outside the shared roots (Dec 2026).** A workspace may set its own
  absolute `installsRoot` and `inputsRoot`; every command then finds its install,
  backups and input folder there. The two private ViperUI installs (`Viper UI`,
  `Viper VUI` under `B:/Viper-Desktop`) use both plus `pushOnly`. They are homes
  of `sovereign-females` with the same image sets as Sovereign Females, so every
  Female deploy keeps them current. Their own `_` folders hold the user's
  hand-curated snapshots. Never copy their prompts or `_` folders into
  the repository; rework anything worth keeping in another install and pull from there.
- **`_raw` holds originals, in every install (Dec 2026).** Any install the ST
  tools touch (ST workspaces, ViperUI, the general `ComfyUI` install) may keep
  renamed but unmodified downloads (marketplace templates and workflows) in
  `_raw` as references to start from. Deploy, pull and the coming upgrade
  never change, move or pull them (tested).
- **The general `ComfyUI` install (Dec 2026)** is the safe-for-work place outside
  Sovereign Test for trying new engines and templates end to end. It is a
  `sovereign-females` home with the same image sets, so it gets nodes, templates,
  the Female set and inputs like the other homes. It is not push-only: `pull`
  mirrors its `_custom` into `workflows/_custom/ComfyUI`. Its Comfy Desktop
  settings use `ComfyUI-Inputs\ComfyUI` and `ComfyUI-Outputs\ComfyUI` (not the
  shared folders) so the synced images load.
- **A new install is a clone, so clean it:** cloning a workspace copies everything it holds. Add its `homes` rule, set it `active`, then `deploy --all -w "<Workspace>"` (preview with `--dry-run` first).
- **Studio backdrop is light grey (Oct 26, 2026).** Generated prompts take it from `backgrounds/studio/grey-even`. Hand-made items
  (`zz_Shots`, curated, captured shots, `prompts/_edit`) are never regenerated; the one-time cream-to-grey swap in them is done
  (its `backdrop` tool was retired December 7, 2026), so edit any remaining hand-made wording by hand.

## Where files live

Folder locations are set once in `workspaces.json` under `paths`; the tools read them from there.

Repository-local disposable scratch belongs in ignored `tmp\`. Intentionally
retained machine-local backups, evidence and archives belong in ignored
root `_local\` (`backups\`, `evidence\`, `archive\` as applicable). `_local\`
is not scratch and is not transferred by Git; do not point generated outputs
or tests there by default.

```text
B:\Sovereign Territories\Models        original reference photos: the source, never an upload target
B:\Sovereign Territories\Masters       hand-picked keepers copied from the output (what the backup script protects)
B:\Comfy-Desktop\ComfyUI-Installs      the workspaces (code and workflows)
B:\Comfy-Desktop\ComfyUI-Inputs\<Workspace>   that workspace's own input images: transient copies
B:\Comfy-Desktop\ComfyUI-Outputs\<Project>   raw output, one folder per project; the prefix sorts it by <set>/<Hero>/<phase>/...
```

Each workspace writes to the project folder named by its `output` setting in `workspaces.json` (set in ComfyUI as that install's
output directory), and the prefix inside it does not change:

| Output project folder | Written by | Sets inside |
| --- | --- | --- |
| `Sovereign Territories` | Drakn Sisters, Drakness, Drakn Bound, Elder Dragons and the Sovereign Territories brand workspace | `drakn-sisters`, `drakn-bound`, `elder-dragons`, `sovereign-territories` |
| `Angel Primes` | the Angel Primes workspace (a test bed; it never produces final artwork) | `angel-primes` |
| `Sovereign Dawn Series` | the Sovereign Dawn Series workspace: the card set, kept apart from experiments | `sovereign-dawn` |

Everything under `Comfy-Desktop` is a transient copy of something that lives in the repo or on the working drive.
`python tools\workflows\sync_inputs.py` copies, into each workspace's own folder, exactly the images that workspace's workflows load
(preview first, then `--apply`). Set each install's input and output folders in ComfyUI (the `--input-directory` and
`--output-directory` launch arguments), then retire the old shared folders. Until a folder exists, the tools fall back to the
old shared one.
