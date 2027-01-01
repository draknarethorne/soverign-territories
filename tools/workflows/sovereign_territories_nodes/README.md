# ST filename nodes (sovereign_territories_nodes)

> **Moved to tooling (December 21, 2026); renamed December 30, 2026
> (SC13m).** The node package lives in
> [tools/workflows/sovereign_territories_nodes](./) and the
> converter in [v2_workflows.py](../v2_workflows.py).
> Deploy installs it through `bin\comfy-nodes.cmd` and converts `"v2"`
> workspaces (see the [workflow runbook](../../../workflows/README.md#v2-workspaces-and-the-_static-mirror)).
> This page remains the node reference and history; its links to the code
> point at the current location. Until December 30 the nodes were
> `STPOCLoadImage` ("ST POC Load Image + Filename") and `STPOCFilenamePrefix`
> ("ST POC Filename Prefix") in the installed folder `st_filename_naming_poc`.
> Every workspace was migrated on December 31, 2026 (SC13k) and the old names,
> their aliases and the old folder's retirement were then removed: a workflow
> still saved under an old name no longer loads as is. ST Upgrade, deploy and
> `v2_workflows.py` rename those nodes first and then convert them by the
> shared rule (SC16a), so an early V2 found later still upgrades in place.

Originally a standalone custom-node prototype.
The matching workflow is
[ST2_Qwen_Edit_V2.json](../../../workflows/_templates/ST2_Qwen_Edit_V2.json).
It is based on the existing Qwen image-edit graph, not text-to-image; model,
prompt, sampler and resize settings are preserved from
[ST2_Qwen_Edit.json](../../../workflows/_templates/ST2_Qwen_Edit.json).

## Install in a test workspace

`bin\comfy-nodes.cmd -w "WS"` previews and `--apply` performs steps 2 and 3
(backing up changed files); the manual steps remain for other installs.

1. Stop the selected test ComfyUI installation.
2. Create `ComfyUI\custom_nodes\sovereign_territories_nodes` inside that installation.
3. Copy the package's Python files ([**init**.py](__init__.py),
   [naming.py](naming.py), [folders.py](folders.py), [jobs.py](jobs.py),
   [batch.py](batch.py), [upgrade.py](upgrade.py), [adaptations.py](adaptations.py),
   [prompt_nodes.py](prompt_nodes.py), and the shared `prefix_naming.py` and
   `tools/prompts` slot modules) and the [web](web)
   folder into that folder. Keep them together; no extra packages are
   required beyond ComfyUI.
4. Restart that installation and open
   [ST2_Qwen_Edit_V2.json](../../../workflows/_templates/ST2_Qwen_Edit_V2.json).
5. Select your own image in **ST Load Image**. The inherited
   template image is only a placeholder, not a supplied test asset.
6. **ST Filename Prefix** needs no field filled in: the default layout is
   "Category and character folders", `group` comes from the deployed set or
   the install, and stage, label and variant come from the workflow's own
   path when it is queued. Fill an advanced field (right-click, "show
   advanced inputs") only to override it. When ready, manually queue one
   image in the test installation and inspect its normal output directory.

Uninstall by removing only the installed `sovereign_territories_nodes` folder
while that installation is stopped. Existing outputs are not removed.

## Nodes and controls

- **ST Prompt** (`STPrompt`) and **ST Adaptations** (`STAdaptations`), the V3
  prompt nodes (Phase 1a, Pose only). ST Prompt holds the complete prompt and
  negative. ST Adaptations takes the prompt. With **Adaptations** off ("Use
  current prompt") it passes the prompt unchanged. When it is on, a `pose`
  choice replaces the prompt's Stance, Head and Pose lines. It then renders
  the prompt for the engine the workflow runs, and outputs `prompt`,
  `variant` (the swapped choice, for the prefix node) and `summary`. The
  choices come from the install's `st-slot-choices.json`, which
  `comfy-nodes --apply` and deploy publish. An engine copy built at queue
  time carries both nodes with all their widgets, linked to that engine's
  prompt subgraph (`web/prompt_link.js`), so the swap and the engine's
  rendering run in the copy. The prompt box gets the node's room and the
  negative box stays short; on any node a text box fed by a link shrinks to
  its label (`web/node_fit.js`). Design and rules:
  [as built](../../../docs/design/st-comfyui-panels.md#as-built-st-prompt-and-st-adaptations).

- **ST Load Image** (`STLoadImage`) subclasses core `LoadImage`, retaining its
  dropdown/upload, pixel/mask loading, validation and file-change caching.
  Its `filename` output is the original the image came from: for a generated
  PNG it follows the workflow data ComfyUI saved inside each output back to
  the first loaded image (up to eight steps; it stops at a graph with several
  loaders). Its `selected` output is the raw selection, including any
  ComfyUI annotation such as `[output]`.
- **ST Folder Queue** batches the open workflow over an input folder. Every
  V2 workflow has one (deploy adds it; the `_static` copies don't), and you
  can add it to any workflow from the node menu (Sovereign). Choose
  `queue_folder` (`(all categories)`, a category such as `Sisters`, or a
  character folder such as `Angels/Angelica`), `max_images_per_character`
  (default 10, up to 500) and `runs_per_image`, press **Queue folder** and
  confirm the job total. It sets the workflow's image loader to each file
  in turn, queues it, then restores your selection. It walks subfolders by
  name, takes at most `max_images_per_character` images per character
  (counted across the character's subfolders too), enters only the
  Sisters/Angels/Models... category folders from the top, and skips
  `archive`, `3d`, `clipspace` and `_`/`zz_` folders. The workflow needs
  exactly one active image loader. The node never runs: a normal Run
  ignores it. Don't press Run while it is queuing; it stops at the first
  job ComfyUI refuses.
- **ST Filename Prefix** (`STFilenamePrefix`) parses the filename and supplies a `STRING` to
  standard `SaveImage.filename_prefix`. Its outputs are, in order, the
  prefix, a `summary` of every token's value, then one output per token
  (`group`, `category`, `character`, `stage`, `engine`, `variant`, `name`,
  `label`, `id`, `source_stem`) and `status`. The connected string controls
  saving, not the saver text widget.
- Standard **SaveImage** retains its own counter and PNG metadata handling.

Prefix tokens:

| Token | Source |
| --- | --- |
| `{name}`, `{id}` | Person name and photo ID parsed from the filename |
| `{source_stem}` | The input basename without its extension, sanitized |
| `{category}` | The first `Sisters`, `Angels`, `Models`, `Prospects`, `Potentials`, `Artists` or `Various` folder in the path (`Unsorted`, with a warning, when absent) |
| `{character}` | The `character` field if filled; else the folder after the category (`Angels/Angelica/...` gives `Angelica`; a Model's person folder such as `petra_cole`); else the leading name of a generated output; else the person name |
| `{group}` | The `group` field, else the install's workspace name as a lowercase slug (`Sovereign Test` gives `sovereign-test`; published per install as `user/default/st-workspace.json`, else the install folder's name, with a status note). |
| `{stage}`, `{label}` | The advanced fields when filled (overrides). Blank: derived from the workflow's path stamped at queue time (`workflow.extra.st_source`): `_custom/Curated/0_Edit/0b_Background/0b_Background_Basic.json` gives stage `_custom/Curated/0_Edit/0b_Background` (a `_` branch folder and every folder below it stay, so branches never share outputs) and label `0b_Background_Basic` (the last stage folder's word leads the label only when the name lacks it: `4_Wardrobe/Armor_Raven` gives `Wardrobe_Armor_Raven`). With no stamp, the prompt is named by `{category}/{character}/{name}_{Engine}_{id}` with a status note. |
| `{engine}`, `{Engine}` | The advanced `engine` field (`Qwen21`): `{Engine}` as written, `{engine}` lowercased (`qwen21`), so every engine, Qwen included, gets an output folder of its own and a new engine needs no code change. Blank: an engine word leading a filled label, else the model the prompt loads, else the path's engine folder or word. Without an engine token in the template, the engine goes in front of the label. |
| `{variant}` | The advanced `variant` field, else the path: the file-name suffix after a neighbour's name in the same folder (`0b_Background_Basic.json` next to `0b_Background.json` gives `Basic`; generated `Female_Qwen_Edit_Background_Basic.json` gives `Basic`). An empty variant drops `/{variant}`, `{variant}/` or `_{variant}`; `{stage}` never holds it, and a template without `{variant}` gets one straight after `{stage}`. |

Any other empty value is left out of the path with a status note instead of
failing the run. Status (SC13 in the
[ST ComfyUI tools plan](../../../docs/plans/2026-12-30-st-comfyui-tools.md)):
implemented and installed in Sovereign Test. Run, ST Queue and the
command-line batch all add the path stamp (SC13e), and `comfy-nodes --apply`
and deploy publish the workspace file (SC13d). A workflow queued some other
way has no stamp and uses the no-path layout.

| Layout | Prefix template |
| --- | --- |
| Custom | The editable `custom_template` field; it starts as the default preset's pattern. Editing it never changes a named preset |
| Character folder, person file | `{group}/{character}/{stage}/{variant}/{engine}/{name}_{Engine}_{label}_{id}` |
| Character folder and file | `{group}/{character}/{stage}/{variant}/{engine}/{character}_{Engine}_{label}_{name}_{id}` |
| Category and character folders (default) | `{group}/{category}/{character}/{stage}/{variant}/{engine}/{name}_{Engine}_{label}_{id}` |
| Person folder | `{group}/{character}/{name}/{stage}/{variant}/{engine}/{Engine}_{label}_{id}` |
| Variant below engine | `{group}/{category}/{character}/{stage}/{engine}/{variant}/{name}_{Engine}_{label}_{id}` |
| Engine before stage | `{group}/{category}/{character}/{engine}/{stage}/{variant}/{name}_{Engine}_{label}_{id}` |
| Engine first | `{group}/{engine}/{category}/{character}/{stage}/{variant}/{name}_{Engine}_{label}_{id}` |

The exact preset patterns live in `LAYOUTS` in [naming.py](naming.py).

Picking a preset copies its pattern into the `custom_template` box, so you
can see exactly what it uses (a small front-end script in [web](web)).
Editing the box then switches the layout to Custom and keeps the edit.
Picking Custom from the list brings back the template typed before the
first preset was chosen (kept in the node's properties). A workflow saved
with a preset shows that preset's pattern when it opens. The node still
uses the preset's pattern for a preset layout, so the box is only a view
until it is edited.

The V2 template and converted workflows also wire the `summary` output into
the core **Preview as Text** node (titled "ST Resolved Filename"; "Resolved
filename values" before SC13m). After
a run it lists every token's value (`(blank)` when empty), then the actual
prefix. In an older converted workflow, add **Preview as Text** and connect
`summary` to it by hand; deploy upgrades generated workflows saved before the
engine field (8 widget values) to the 10-value node and rewires the preview.

No date placeholder
expansion is provided by this node. New widgets and outputs were appended
after the earlier ones, so workflows saved with the four-field node keep
their values and links; the engine field reorders the outputs, so links are
remapped by output name when deploy upgrades a node.

Example: `Angels/Angelica/angelica_vale_image_7513772789697085962_944x1104.png`
queued from `Female/0_Edit/background/Female_Qwen_Edit_Background_Basic.json`
(a Qwen model, group `sovereign-females`, every other field blank) produces
`sovereign-females/Angels/Angelica/0_Edit/background/Basic/qwen/angelica_vale_Qwen_Edit_Background_Basic_7513772789697085962`,
before SaveImage adds its counter and extension. The same image queued from
the hand-made `_custom/Curated/0_Edit/0b_Background/0b_Background_Basic.json`
in Sovereign Test produces
`sovereign-test/Angels/Angelica/_custom/Curated/0_Edit/0b_Background/Basic/qwen/angelica_vale_Qwen_0b_Background_Basic_7513772789697085962`:
the `_` branch folder stays in the stage, so copies never share outputs. A Sarazin `2_Bare` loading
the Prime output traces back to `Models/petra_cole/...`, so with `character`
set to `Sarazin` it keeps `petra_cole` and the photo ID.

## Parsing and fallback behavior

- Recognizes `<name>_image_<digits>`, `<name>_shot_<digits>` and
  `<name>_photo_<digits>`, with optional underscore suffixes. Names may contain
  underscores; image IDs and shot timestamps remain strings.
- Also recognizes the library's content ID `<name>_pic_<8 hex>` (written by
  `tools/art/originals.py` for photos without a Facebook or screenshot ID) and
  keeps the canonical ID `pic_<8 hex>` unchanged in generated output names.
- The name and ID come only from the file name; folders supply
  `{category}` and `{character}`. Windows or `/` separators, `file:///` URLs,
  surrounding quotes from a pasted path and ComfyUI's `[input]`/`[output]`
  suffix (after a space) are handled.
- A recognized name can be retained without an ID. Numeric-only filenames
  provide an ID but no name. Generic names such as `various`, `female` and
  `alpha_male` are not treated as person identities.
- Missing names use editable `fallback_name` (default `Unknown`).
- Missing IDs use editable `fallback_id`, or `file-` plus twelve hex characters
  of a filename SHA-256. This is a stable filename-derived label, **not**
  a catalog photo ID, content hash or guaranteed globally unique identifier.
- Generated Qwen and FireRed outputs use `_Qwen_` or `_FireRed_`
  (case-insensitive) to mark the end of
  the name, so multi-part names can keep their underscores. With the standard
  SaveImage counter present, the parser accepts a numeric ID of at least ten
  digits or a `file-` fallback label before the counter or, for older POC
  outputs, immediately before `_Qwen_`. The counter is never the ID.
- Fallbacks are independent, with warnings in the ComfyUI console and the
  `status` output. Other generated filename conventions are not guessed.
- A text-to-image workflow (`ST0_Qwen_Text_V2`, no image loader) leaves
  `filename` unlinked: the render is named by the character field, else
  the generated workflow's hero, else `fallback_name`, with no category or
  ID unless `fallback_id` is set; the status reads "No input image: named
  from the workflow."
- Names are sanitized for Windows paths. Absolute paths, traversal, reserved
  path components and unsupported placeholders fail explicitly.

Output paths are relative to the selected installation's normal ComfyUI
output directory. This prototype does not change configured output roots or
write into the photo library.

## Scope and follow-up

The generator, workspace configuration and existing workflows are unchanged.
No generator mapping selects this new template. Its `ST` filename does match
the existing stage-template deployment glob, so a later explicit template
deployment may include it; it requires this package in the receiving install.

The Sovereign Females pilot uses workspace-owned copies under `zz_Workflows`
(also installed in Sovereign Test): every `0_Edit` workflow, the Qwen Prime,
Bare and Footwear workflows in `1_Alpha`, and a wardrobe sample (see
[Converting existing workflows](#converting-existing-workflows)). Select a named likeness input instead of the
inherited placeholder. The copies preserve the prompts and use the standard
Sovereign Females output tree with the parsed name and an ID before the
counter. Run Background first, then load its saved PNG into Prime to try the
round trip. The loader reads the workflow data ComfyUI already saves in each
PNG; nothing new is written into images.

Renamed or copied workflows are separated by their path: every queue route
stamps the workflow's workspace-relative path into `workflow.extra.st_source`
(SC13e), and the node derives stage, label and variant from it, so a
workflow moved into another folder or `_` branch writes under its new path
with no field to fix. Tracking a rename after outputs exist is not
implemented; old outputs stay where they were written.

[DESIGN-NOTES.md](DESIGN-NOTES.md) records the exploration so far: an
embedded identity record, a lookup order for source and generated images,
placeholders such as `{engine}` and `{workflow}`, and how this could relate
to likeness preparation and workflow generation. None of it is decided.

## Reproduce on another machine

Everything the trials needed is in the repository:

| Piece | Repository source | Where it goes |
| --- | --- | --- |
| Node package | [**init**.py](__init__.py), [naming.py](naming.py) and [web](web) | `ComfyUI\custom_nodes\sovereign_territories_nodes` in each install that uses it (`st_filename_naming_poc` before December 30, 2026) |
| POC template | [ST2_Qwen_Edit_V2.json](../../../workflows/_templates/ST2_Qwen_Edit_V2.json) | Workspace root via a template deploy |
| Sovereign Females pilot | [zz_Workflows](<../../workflows/_custom/Sovereign Females/zz_Workflows>) | `zz_Workflows` in that workspace |

1. With each target install stopped, copy the two node files as in
   [Install in a test workspace](#install-in-a-test-workspace).
2. Preview, then apply, the template and pilot deploys:

   ```text
   bin\deploy.cmd --templates -w "Drakness" --dry-run
   bin\deploy.cmd --include custom -w "Sovereign Females" --group sovereign-females --match zz_Workflows --dry-run
   ```

   Rerun each without `--dry-run` after checking the preview.
3. Start the install and confirm the **ST Load Image** and **ST Filename
   Prefix** nodes appear.

The first pilot copies were made by hand from the generated `Female` Qwen
workflows; the current set is produced by [v2_workflows.py](../v2_workflows.py) below. The
core loader is replaced by **ST Load Image** (then named ST POC Load Image +
Filename), and a Custom **ST Filename Prefix** node is linked to `SaveImage`. The
December 15 copies use templates such as
`sovereign-females/{name}/1_Alpha/1_Prime/{name}_Qwen_Alpha_1_Prime_{id}`;
conversions from December 21 filled `group`, `stage` and `label`; since
December 31 (SC13) conversions keep only `group` and leave the advanced
fields blank (see below).
Prompts and other settings are unchanged. `bin\pull.cmd` rewrites the unused
`SaveImage` text widget to its `_custom` value; the linked prefix still
controls saving. The copies do not follow later prompt changes to the
generated set until they are regenerated.

## Converting existing workflows

[v2_workflows.py](../v2_workflows.py) makes the same change automatically. It previews by
default and writes only with `--apply`:

```text
python -B tools\workflows\v2_workflows.py copy SRC DEST [--match GLOB] [--root DIR] [--verbose]
python -B tools\workflows\v2_workflows.py inplace SRC --backup-dir DIR [--match GLOB] [--root DIR] [--verbose]
```

- Only graphs with exactly one top-level `LoadImage` and one `SaveImage`,
  `SaveImageAdvanced` (Qwen polish) or `SaveVideo` convert. Multiple loaders
  or savers, `ST*` stage templates and anything under `_raw`, `_templates`
  or `_archive` are skipped (`--verbose` lists the reasons), so reruns are
  safe. A video names itself from the still it loads. The `_V2` stage
  templates come from `v2_workflows.py templates` instead.
- Converted and already-converted (V2) workflows get the shared conversion
  rule ([filename prefix design](../../../docs/design/st-filename-prefix.md),
  Conversion): the default preset, or a Custom template given `{variant}`
  (one with literal text is replaced by the default), with group, stage,
  label, character, engine and variant blank. The node derives them from
  the workflow's path when it runs. A V2 workflow already current is
  skipped.
- The preview lists what each workflow derives from its path relative to
  `--root` (the install's workflows folder SRC sits in; default SRC), each
  replaced template, and a `!` line for anything not derivable (a file at
  the workflows root, no stage folder). A `%date%`-style SaveImage prefix
  also gets a warning, because linked prefixes are not expanded by the
  frontend.
- A **Preview as Text** node is added below the prefix node, linked to
  `summary`.
- Loader, SaveImage, prefix and preview nodes take the positions and sizes arranged in
  [ST2_Qwen_Edit_V2.json](../../../workflows/_templates/ST2_Qwen_Edit_V2.json)
  when their node IDs match the template.
- `copy` mirrors SRC's folder tree under DEST and keeps any existing target,
  so a refresh must write into an empty DEST and then replace the old copies.
  The Sovereign Females pilot was regenerated this way on December 15 (218
  workflows) from the deployed workspace `Female` tree: `0_Edit` from
  `Female\0_Edit` (45), and `zz_Workflows\1_Alpha` from `Female\1_Alpha` with
  the Qwen Prime, Bare and Footwear workflows
  (69, `--match '[123]_*_qwen_*'`) and a wardrobe sample of 104: the
  alphabetically first outfit in each of the 13 `4_Outfits` categories, with
  its 8 standard variants (Qwen and FireRed, each base, `3QG`, `3QR` and
  `Crouch`). It was made with `--match '4_Outfits/<category>/<outfit>/*'`,
  one run per outfit. Because `--match` uses `fnmatch`, whose `*` also matches
  `/`, that run also picked up the nested `celestial/covered/hair-touch`
  outfit and the extra `_A` framing of `celestial/covered`; those 12 were
  removed afterwards.
- `inplace` is for hand-made workflows. With `--apply`, it needs a backup
  folder outside ROOT and copies each file into a timestamped subfolder
  before rewriting it. Generator-managed workflows converted in place are
  overwritten by the next refresh, so convert copies of those instead.

Restart is not needed after converting, but the install must already have the
node package. Refresh the ComfyUI workflow list to see new copies.

## Validation

Run the independent tests from the repository root:

```text
python -B -m unittest discover -s tools\workflows\sovereign_territories_nodes\tests -v
```

Tests cover parsing, folder category and character, presets and workflow
fields, saved-prompt tracing, independent fallbacks, custom layouts, invalid
paths, core-loader delegation, template wiring/settings preservation and
converter fields, placement, wiring, skips, backups and repeat safety.
[preset_sync.test.mjs](tests/preset_sync.test.mjs) covers the preset box
logic with plain Node.js (run by the suite when `node` is installed); the
script's behavior in the ComfyUI frontend itself is checked by hand. They mock
ComfyUI's loader and do not establish installed upload behavior, rendering,
frontend compatibility or actual saved outputs. The tests run in `bin\validate.cmd`.
