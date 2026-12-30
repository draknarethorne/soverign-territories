# ST filename prefix node: design

**Status:** approved, not built. The direction was decided with the user
on 2026-12-30 and the plan approved the same day. Work: SC13 in the
[ST ComfyUI tools plan](../plans/2026-12-30-st-comfyui-tools.md#sc13-field-free-prefix-node),
which keeps the user's words. Evidence: the
[prefix-field analysis](../analysis/st-comfyui/2026-12-30-prefix-fields.md).
Today's (as-built) behavior is in the
[filename node README](../../prototypes/comfy-filename-naming/README.md)
and the [ST ComfyUI panels](st-comfyui-panels.md); this document replaces
those rules once SC13 is delivered.

## Goal

A prefix node (`STPOCFilenamePrefix`, `tools/workflows/filename_node/`)
that needs no field filled in. It works out every value when it runs.
A filled field is an override, never a requirement.

Today ST Upgrade and deploy `convert` write layout `Custom` with a
hard-coded template and leave `group`, `stage` and `label` blank, so
`resolve_prefix` stops with "Fill in the node's ... field(s)". Generated
workflows avoid this only because deploy pre-populates every field.

## Inputs

The input order and the saved `widgets_values` order do not change
(layout, custom_template, fallback_name, fallback_id, group, stage, label,
character, engine, variant). Moving an input between basic and advanced
never reorders it.

| Input | Shown | Blank means |
| --- | --- | --- |
| `filename` | Always (a link from the ST loader) | Required link |
| `layout` | Basic | Default: the "Category and character folders" preset |
| `custom_template` | Basic (shows the chosen preset's pattern; SC13-D8) | Used only when `layout` is Custom |
| `group` | Basic | The workspace name (see [Group](#group)) |
| `fallback_name` | Basic | `Unknown` when the image name has no person name |
| `fallback_id` | Basic | No ID, as today |
| `stage`, `label`, `variant` | Advanced | Derived from the queue-time path stamp |
| `engine` | Advanced | Derived from the queued prompt's model loader |
| `character` | Advanced | The input image's folder, as today |

- The advanced inputs sit behind the frontend's "show advanced inputs"
  toggle. If the installed frontend has no `advanced` input option, the
  node's web extension collapses them into its own "Advanced" group.
- The node's description says: "Group is the only field you might set;
  leave the rest blank."
- Regenerated and converted workflows save stage, label, character,
  engine and variant empty. Only generated workflows save a group.

## Group

| Workflow | Group | Who sets it |
| --- | --- | --- |
| Generated, in any workspace | Its set: the `data/art/_sets/<group>` folder name, for example `sovereign-females` for Female workflows in Sovereign Test | Deploy, from the set |
| Converted, older or hand-made, with the field blank | The workspace name as a slug: lower case, spaces to dashes (`Sovereign Test` gives `sovereign-test`, `Viper UI` gives `viper-ui`) | The node, at run time |
| Filled in by the user | That value | The user (an override) |

The node runs in the ComfyUI server and cannot read
`workflows/workspaces.json`. `comfy-nodes --apply` and deploy publish the
workspace name into a small per-install file,
`ComfyUI/user/default/st-workspace.json` (`{"workspace": "Sovereign Test"}`),
beside the `st-engine-choices.json` deploy already publishes. Push-only (Viper) installs get
it too. If the file is missing, the node uses the install folder's name,
slugged the same way, and says so in its status output. This is install
configuration, not a workflow field.

Hand-made outputs in a workspace whose name is not one of its sets
(Drakness, Sovereign Dawn Series, Viper UI, Viper VUI, ComfyUI) land in
their own workspace-named group folder, beside the generated set folders.
The literal `females` group in today's Curated workflows goes away; their
outputs move to `sovereign-test`.

## Layout

- The default layout is the "Category and character folders" preset
  (`DEFAULT_TEMPLATE`), not Custom. Generated and converted workflows save
  the preset name.
- Custom starts from that preset's pattern. Editing the shown pattern
  switches the drop-down to Custom, and picking Custom again brings back
  the typed text (`web/preset_sync.js`, unchanged).
- A saved Custom template that equals a preset is shown as that preset.

## Variant

1. **`{stage}` never holds the variant.** The variant is always a value of
   its own. If the stage's last folder equals the variant
   (case-insensitive), that folder is removed. The hidden rule that
   appends the variant to the stage when the template has no `{variant}`
   is retired.
2. **Every preset names `{variant}`.** It goes straight after `{stage}`,
   where the variant appears today, so output paths stay the same:

   | Preset | Changed part |
   | --- | --- |
   | Character folder, person file | `{character}/{stage}/{variant}/{engine}/...` |
   | Character folder and file | `{character}/{stage}/{variant}/{engine}/...` |
   | Category and character folders (default) | `{character}/{stage}/{variant}/{engine}/...` |
   | Person folder | `{name}/{stage}/{variant}/{engine}/...` |
   | Variant below engine | unchanged (`{engine}/{variant}/`) |
   | Engine before stage | `{engine}/{stage}/{variant}/...` |
   | Engine first | `{character}/{stage}/{variant}/...` |

   An empty variant leaves no folder or separator (`drop_field` in
   `naming.py`). Any other value still empty after derivation (group,
   stage, engine or label) is left out of the path the same way, with a
   note in the node's status output, instead of failing the run.
3. **Older Custom templates** without `{variant}` get `/{variant}` inserted
   after `{stage}`, at run time and when ST Upgrade or deploy `convert`
   saves the workflow.
4. **Source, first match wins:** the advanced `variant` field; the variant
   derived from the path stamp; nothing (no variant folder).

## Run-time derivation

Whenever a field is blank, the node derives it. The path is read only when
the stage or the label is blank, so a workflow that fills both (an older
generated one) keeps its saved naming and gains no variant from its path.

| Value | From |
| --- | --- |
| `stage` | The folders between the set or `_` folder root and the workflow file, without an engine folder or a trailing variant folder (`_custom/Curated/0_Edit/0b_Background/x.json` gives `0_Edit/0b_Background`) |
| `label` | The file stem without the stage code and the engine (`0b_Background_Basic` gives `Edit_0b_Background_Basic`); a generated `Hero_Engine_label` stem gives just its label (`Sarazin_Qwen_Alpha_1_Prime` gives `Alpha_1_Prime`) |
| `variant` | The file-name suffix parse that ST Upgrade already uses (`Basic`, `Bust`, `Relaxed-Front`) |
| `engine` | An engine word leading a filled label (`Qwen21_Edit`); else the queued prompt's model loader (hidden `PROMPT` input; a Python port of `graphEngine`), only when the template names the engine; else the path's engine folder or file-name word; else a filled label's first word as today |
| `group` | The per-install workspace name (above) |
| name, id, character, category | The input image, as today |

For generated workflows, the exact stage and label rules follow the
deploy folder layout; the SC13 parity check pins them down.

### Path stamp

The node cannot see which file a queued workflow came from. At queue time
the front end writes the workflow's saved path, relative to the install's
workflows folder, into `workflow.extra.st_source` of the queued copy (not
the saved file). The node reads it through the hidden `EXTRA_PNGINFO`
input, so every saved PNG also carries it as provenance.

- Every queue route stamps: the standard Run button, ST Queue, ST Batch
  and the command-line batch (`bin\batch-queue.cmd --apply`, which queues
  through the browser).
- ST Queue and ST Batch stamp each job with the source workflow's path.
  Their reused editor tabs (`ST_TABS`) and ST Live keep the stamp a job was
  built with; the Run hook never overwrites it with the scratch tab's own
  path.
- A prompt with no stamp (another tool or the API) falls back to
  `{category}/{character}/{name}_{Engine}_{id}` with a warning in the
  node's status output, not an error. A workflow whose path gives no
  stage (a file at the workflows root) is listed by the conversion
  preview, so the user fills in the stage or moves the file (SC13-D10).

## Conversion

ST Upgrade (JS `upgradeWorkflow` and compose) and deploy `convert`
(`v2_workflows.py`, including `make_template` and `as_format`) share one
rule, with JS and Python parity fixtures:

- write the default preset, or a Custom template normalized to name
  `{variant}` (shown as a preset when it matches one), never a literal
  hard-coded path;
- clear stage, label, character, engine and variant; clear the group too,
  except that deploy writes a generated workflow's set group;
- pad older 4- and 8-value nodes to ten values;
- add a prefix node to a standard workflow that has none;
- preview first, listing for each workflow what is derived, any template
  replaced, and anything that cannot be derived.

## Folder boundaries

- Migration edits `_custom`, `_dynamic` and `_originals` in place in each
  install, after the usual backup to `.sovereign\workflow-backups`.
- Viper installs are push-only. Workspace-only `_` folders are never
  pulled; only `_custom` keeps its repository mirror through `pull`.
- `_raw`, `_templates` and `_archive` are never touched.
- Reports keep counts and paths in ignored `tmp\`, never prompts or
  workflows. Repository test fixtures are synthetic.
