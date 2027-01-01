# ST filename prefix node: design

**Status:** built (SC13, December 30–31, 2026): implemented, tested and
installed in Sovereign Test, where the user checked a hand-made
workflow's output path in the browser on December 31. The other installs
wait for the user (SC13j and SC13k). The direction was decided with the
user on 2026-12-30. Work: SC13 in the
[ST ComfyUI tools plan](../plans/2026-12-30-st-comfyui-tools.md#sc13-field-free-prefix-node),
which keeps the user's words. Evidence: the
[prefix-field analysis](../analysis/st-comfyui/2026-12-30-prefix-fields.md).
Operating details are in the
[filename node README](../../tools/workflows/sovereign_territories_nodes/README.md);
the [ST ComfyUI panels](st-comfyui-panels.md) design covers the tabs.

## Goal

A prefix node (`STFilenamePrefix`, `tools/workflows/sovereign_territories_nodes/`)
that needs no field filled in. It works out every value when it runs.
A filled field is an override, never a requirement.

Before SC13, ST Upgrade and deploy `convert` wrote layout `Custom` with a
hard-coded template and left `group`, `stage` and `label` blank, so
`resolve_prefix` stopped with "Fill in the node's ... field(s)". Generated
workflows avoided this only because deploy pre-populated every field.

## Guiding principle

**Workflows may share a folder; their outputs never share an output
folder.** Keeping several workflows in one folder makes them easy to pick
in the GUI. Their renders must still land in separate folders, not one
folder told apart only by file names. That is what the variant is for, and
every naming rule here serves it (user, 2026-12-30, in the plan's sources).

- **One set of rules, one home.** The generator, deploy `convert`, ST
  Upgrade, the node and the queue panel all call the same naming functions
  (see [Shared naming module](#shared-naming-module)). A rule the generator
  used to pre-populate a field is the rule the node uses to derive it.
- **The workflow's location and name are the truth.** A hand-typed
  SaveImage prefix or old field value in a converted workflow is not
  trusted; it was often left stale while the workflow was edited by hand.
  The audit lists where the new path differs from it.
- **Edge cases are visible.** A value left out of the path, the no-stamp
  layout, an engine mismatch, or two workflows resolving to one output
  folder appear in the node's status and in the SC13h audit, never
  silently.
- **A name shows its last stage, not the whole path.** A workflow name
  need not repeat what its folders already show (a collection folder, a
  hero's own folder, the folders above its own), but the output file name
  always shows the last stage-coded folder: kept when the name holds it,
  added by the label when it does not (SC13-D18). Renames apply this to
  hand-made workflows now. The art open topics' AT30 applies it to
  generated short names only after a re-audit of every generated set
  (`bin\audit.cmd prefix`, AT30 by folder shape), because some folders,
  such as `2_Studies` and `3_Layers`, are named unevenly (user,
  December 30).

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
   its own. If a filled `stage` field's last folder equals the variant
   exactly (same case), that folder is removed. A stage derived from the
   path is never stripped: its folders are real path folders, so
   `0_Edit/enhance` keeps `enhance` beside the variant `Enhance`. The hidden
   rule that appends the variant to the stage when the template has no
   `{variant}` is retired.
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
   derived from the path stamp by the neighbour rule below; nothing (no
   variant folder).
5. **Neighbour rule (the generator's `add_output_subsections`).** The
   node compares the workflow with its neighbours: the other workflow
   files in the same folder whose names parse to the same hero (or none)
   and the same engine word (or none). Copies and unrelated files are
   ignored.
   - The words all neighbours start with are dropped. The words left over,
     joined with `-`, are the variant: `Scene_Alchemist` among `Scene_*`
     gives `Alchemist`; `Bare_Figure` gives one folder, `Bare-Figure`.
   - One base workflow keeps the folder itself: the one with no words left
     over, or whose words equal the folder's name (`Scene_Glamour` in
     `glamour/`). A workflow alone in its folder gets no variant; its
     outputs are already apart.
   - Folders in the workflow's path stay folders: a workflow in
     `.../Celestial/Skin/` keeps `Celestial/Skin` in its stage. Only the
     name's underscores become `-`.

   Checked read-only on 2026-12-30: against the 3,393 filled generated
   prefix nodes in Sovereign Test, this rule gives every saved variant. A
   rule using only the workflow's own name gave a different variant for
   2,349 of them.

## Run-time derivation

Whenever a field is blank, the node derives it. The path is read only when
the stage or the label is blank, so a workflow that fills both (an older
generated one) keeps its saved naming and gains no variant from its path.

| Value | From |
| --- | --- |
| `stage` | Every folder of the workflow's path up to an engine folder. A hand-made branch keeps its `_` root and every folder below it, coded or not (`_custom/Curated/0_Edit/0b_Background/x.json` gives `_custom/Curated/0_Edit/0b_Background`), so copies in `_custom`, `_dynamic` or a new `_` folder never share output with each other or with generated workflows. Left out: a generated workflow's hero folder, matched loosely (`corin-tidewalker` for `CorinTidewalker`), with every deploy folder above it (Angel Primes' `female/Angelica`, Sovereign Territories' `sovereign-territories`; SC13-D20), and any folder naming the input's character or person (`_originals/Drakness/4_Wardrobe` gives `_originals/4_Wardrobe` for a Drakness input), as `{character}` already shows it. Nothing depends on a folder having a stage code (user, December 30) |
| `label` | The file stem without the engine, led by the word of the LAST stage-coded folder unless the name already holds that folder's code or word, a trailing `s` aside (`0b_Background_Basic` in `0b_Background` stays `0b_Background_Basic`; `Scene_Battle` in `5_Scenes` stays; `Armor_Raven` in `4_Wardrobe` gives `Wardrobe_Armor_Raven`; no coded folder, no stage word). A generated `Hero_Engine_label` stem gives just its label (`Sarazin_Qwen_Alpha_1_Prime` gives `Alpha_1_Prime`). So a name can leave out its stage and the output file still shows it (SC13-D18). A trailing ComfyUI counter (`_00038_`) is ignored |
| `variant` | The neighbour rule ([Variant](#variant), rule 5) |
| `engine` | The queued prompt's model loader (hidden `PROMPT` input; a Python port of `graphEngine`); else the path's engine folder or file-name word. A label or file name naming another engine gives a status warning so the name can be fixed (SC13-D11). The status always shows the engine, even when the layout has no engine tag |
| `group` | The per-install workspace name (above) |
| name, id, character, category | The input image, as today; for a text-to-image workflow see below |

### Text-to-image workflows

A text-to-image workflow (no image loader, one `SaveImage`, such as
`ST0_Qwen_Text_V2` and the Sovereign Territories brand workflows) has no
input image, so its prefix node's `filename` input stays unlinked (SC16).
The render is named by the character field, else the generated
workflow's hero, else the fallback name; the id is the fallback ID or
none, and category, character and ID are left out of the path when
empty. `SaveImage`'s own counter keeps repeated renders apart. A brand
icon in Sovereign Territories gives
`sovereign-territories/SovereignTerritories/brand/icon/qwen/SovereignTerritories_Qwen_Brand_Icon_Darkness`.
Its status reads "No input image: named from the workflow." rather than a
warning. A text graph converts with no folder queue (that queues input
images).

## Shared naming module

The naming functions live in one neutral module,
`tools/naming/prefix_naming.py`: name words, the engine registry, the
sub-phase rule, path derivation and the neighbour rule. The generator
(`source_naming.py`), `v2_workflows.py` and the node all import it.
`comfy-nodes` copies it into each install's node package, as it already
writes `web/engines.js` from `workspaces.json`. It is not edited in the
node package. Only Python needs it: the front end sends just the path
stamp. Python module names say what they hold (`prefix_naming`, not
`st_naming`); the `st_` shorthand belongs to the ComfyUI panels and
front end only.

## Hand-made and converted workflows

Workflows in `_custom`, `_dynamic` and `_originals` were never generated
and often do not follow the generated naming. Conversion (ST Upgrade and
deploy `convert`) applies the same rules and a read-only audit lists every
case first:

| Case | Rule |
| --- | --- |
| Leading words repeating a folder name (`_custom/Curated/Curated_Drakness_Qwen_Armor_Bikini.json`, `_originals/Drakness/4_Wardrobe/Curated_Drakness_Qwen_Armor_Raven_Stance.json`) | Renamed to drop every such word, a hero included when its own folder is in the path (`Qwen_Armor_Raven_Stance`), never the last stage name; a missing stage word is left to the label. Hero-style names elsewhere (`9_Heroes`) keep their hero. Only after the audit shows no two workflows would get the same name (SC13-D18) |
| The engine word not second (`Curated_SovereignTerritories_Harmonize_Qwen_Edit.json`) | Renamed to `<Hero>_<Engine>_<words>` |
| A name without hero or engine (`0b_Background_Basic.json`, `Alpha_1_Prime_Celestial.json`) | Kept; the path supplies the stage word and code. The audit checks for duplicate names |
| A trailing ComfyUI counter (`Angelica_Qwen_Alpha_2_Bare_Crop_00038_.json`) | Ignored by the parser |
| A hand-made collection folder (`_originals/9_Heroes/`) or flattened copy (`_originals/Drakness/4_Wardrobe/`) | Stays where it is; its outputs follow its current location, `_` root included (a folder naming the input's character is left out). The audit counts these and shows the old SaveImage folders it no longer uses |
| Old uncoded folders (`_custom/Shots/Draknoxa/alpha/bare/`) | Stay; the new rules apply as they are; the audit lists them (the user may retire them) |

ST Upgrade and pre-generated workflows enforce the same rules, so both
end up consistent.

### Path stamp

The node cannot see which file a queued workflow came from. At queue time
the front end writes the workflow's saved path, relative to the install's
workflows folder, into `workflow.extra.st_source` of the queued copy (not
the saved file). The node reads it through the hidden `EXTRA_PNGINFO`
input, so every saved PNG also carries it as provenance.

The same queue-time code adds a cache-key input to the prefix node in the
queued prompt: the stamp and the prompt's model names (SC13-D12).
ComfyUI's cache signature includes every input value, so an identical
re-queue reuses the cache and saves no duplicate, while a changed path or
model runs the node again. `IS_CHANGED` cannot help here: ComfyUI calls it
without the hidden inputs.

- Every queue route stamps: the standard Run button, ST Queue (which
  absorbed ST Batch, SC11) and the command-line batch
  (`bin\batch-queue.cmd --apply`, which queues through the browser).
- ST Queue stamps each job with the source workflow's path.
  Its reused editor tab (`ST_TABS`) and ST Live keep the stamp a job was
  built with; the Run hook never overwrites it with the scratch tab's own
  path. A duplicate that ComfyUI opens as `ST Queue (2)` or `ST Live (3)`
  counts as the same scratch tab (`isScratchTab` in `web/stamp.js`).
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
