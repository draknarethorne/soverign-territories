# ST Upgrade and prefix fields: why group, stage and label stay blank

Status: analysis only, for a future branch. No code, workflow or workspace
was changed. Evidence was gathered on Harbor on 2026-12-30 from the repository
and a read-only ST Upgrade preview (`planUpgrade`, which doesn't write) in the
running Sovereign Test GUI.

Kept here from Harbor's git-ignored `tmp\st-upgrade-prefix-fields-analysis.md`
(2026-12-30), unchanged below this note. The work is planned as SC13 in the
[ST ComfyUI tools plan](../../plans/2026-12-30-st-comfyui-tools.md#sc13-field-free-prefix-node);
the decided rules are in the
[filename prefix design](../../design/st-filename-prefix.md). Where this
analysis and the design differ, the design wins (for example, the
fallbacks stay basic inputs). Later decisions supersede parts of the
proposal below: hand-made `_` roots stay in the output path (SC13-D17),
and the label shows the LAST stage-coded folder only when the name lacks
it, so `0b_Background_Basic` stays `0b_Background_Basic` rather than
`Edit_0b_Background_Basic` (SC13-D18).

## Summary

- The filename node never infers anything from the workflow's path or name.
  At run time, it reads only the input image (name, id, character, category)
  and its own fields. If the template uses `{group}`, `{stage}`, `{label}` or
  `{engine}` and that field is blank, it stops with "Fill in the node's ...
  field(s)".
- Both converters fill the fields only when the SaveImage prefix already has
  the shape of a generated workflow
  (`<group>/<hero>/<stage...>/[engine]/[variant]/<Hero>_<Engine>_<label>`).
  Hand-made workflows never have that shape, so they get a literal Custom
  template with blank fields.
- The "dynamic" logic remembered from earlier work is real, but narrower than
  expected. It covers:
  - field sync for generated workflows (`sync_fields`);
  - engine placement in hand-made workflows (`placeEngine`, `withOwnEngine`).
  Nothing parses `_custom`, `_dynamic` or `_originals` paths into group,
  stage or label.
- Result: every hand-made workflow keeps a hard-coded template. Switching one
  to the default layout fails until someone types the group and label.

## Code paths (current behavior)

| Path | Where | What it does for a hand-made workflow |
| --- | --- | --- |
| Run time | `tools/workflows/filename_node/naming.py` `resolve_prefix`; `__init__.py` `make_prefix` (line 158) | Uses only the image and the node's fields. `split_engine` takes the engine from the label's first word when the engine field is blank. Raises an error when a field the template uses is empty. |
| Python convert (deploy `as_format`) | `tools/workflows/v2_workflows.py` `convert` (line 340), `split_prefix` (64), `name_template` (174); `comfy_workflows.py` `as_format` (678) | `split_prefix` returns None, so it falls back to `name_template(prefix, hero)`, a literal `{name}/{id}` template with blank fields. |
| Python refresh | `v2_workflows.sync_fields` (255), called from `comfy_workflows.refresh_values` (715) and line 2556 | Keeps fields in step with the SaveImage prefix for generated workflows only. `_sync_template` rebuilds only `{name}` templates. |
| JS ST Upgrade, non-V2 source | `tools/workflows/filename_node/web/compose.js` `upgradeWorkflow` (about line 485) | Always calls `placeEngine(nameTemplate(prefix, guessHero(...)))`, giving `["Custom", template, "Unknown", "", "", "", "", "", "", variant]`. Unlike Python `convert`, it never tries the generated-shape parse. |
| JS compose, V2 source | `compose.js` `composeWorkflow` → `setPrefixFields` (about line 346) | Hero shape: fills the fields. `nameTemplate` branch: keeps the template. Otherwise ("hand-edited"): only puts `{engine}`/`{variant}` into the Custom template and sets the engine and variant fields. |
| JS queue time | `compose.js` `withOwnEngine` (line 322) | Fills only the engine. |

Python and JS also disagree for a non-V2 source with a generated-shape prefix.
Python fills the fields, but JS ST Upgrade doesn't. This should be fixed by
sharing one rule.

## Live preview evidence (Sovereign Test, read-only)

`planUpgrade` was run with "own engine" plus `qwen21` on two Curated
workflows:

| Source | Row | Template after upgrade | group / stage / label | engine / variant |
| --- | --- | --- | --- | --- |
| `_custom/Curated/0_Edit/0b_Background/0b_Background_Basic.json` | qwen, in place | `females/{name}/0_Edit/0b_Background/{engine}/{variant}/{name}_{Engine}_Edit_0b_Background_Basic_{id}` | blank / blank / blank | Qwen / Basic |
| same | qwen21, create `.../qwen21/0b_Background_Qwen21_Basic.json` | same template | blank | Qwen21 / Basic |
| `_custom/Curated/0_Edit/0p_Pose/0p_Pose_Relaxed_Front.json` | qwen, in place | `females/{name}/0_Edit/0p_Pose/{engine}/{variant}/{name}_{Engine}_Edit_0p_Pose_Relaxed_Front_{id}` | blank | Qwen / Relaxed-Front |

The upgrade inserts `{engine}/{variant}` folders, so the output paths change.
It keeps the literal `females/{name}/...` path, so `{category}` never appears
and `{name}` serves as the character folder. The variant is parsed from the
filename (for example `Relaxed-Front`), which proves that filename parsing is
already partly in place. The same approach could produce the label and stage.

## Installed inventory (Sovereign Test workflows folder)

| Folder | Count | Shape |
| --- | --- | --- |
| `_custom/Curated` | 47 | Literal Custom template, for example `females/{name}/0_Edit/0b_Background/{name}_Qwen_Edit_0b_Background_{id}`. Blank fields; 43 are old 4-value nodes with no group/stage/label at all. |
| `_dynamic` | 220 | Literal Custom template, same style as Curated. All are old 4-value nodes. No repository tool knows this folder; it exists only in the install. |
| `_originals` (9_Heroes etc.) | 27 | Literal Custom, for example `{name}/{engine}/{variant}/{name}_{Engine}_Elegant_{id}`. Blank group/stage/label; engine filled. |
| `_originals/Drakness` | 5 | Default-style template `{group}/{category}/{character}/{stage}/{name}_{label}_{id}` with fields filled by hand (for example `drakn-sisters`, `4_Wardrobe/armor/Raven`, `Qwen_Armor_Raven`). These show the target state. |
| `_originals` (0_Edit, 1_Alpha) | 41 | Standard ComfyUI workflows with no prefix node. The SaveImage prefix looks like `0_Edit/0b_Background/0b_Background`. ST Upgrade would turn these into literal templates too. |

Repository mirrors: `workflows/_custom/Sovereign Test/Curated` (47) matches
the install. The repository's other `_custom` sets have no prefix node and
would convert the same literal way:

- Angel Primes Shots/Snaps
- Drakn Sisters Shots
- Drakness Curated (37)
- Sovereign Females Curated
- Sovereign Territories Curated
- ComfyUI qwen21

These are copy-paste slips in Curated SaveImage prefixes. Fix them in the same
migration:

- `0b_Background_Custom_Bare` saves as `..._Custom_Basic`.
- `0c_Cleanup_Custom_Bare` saves as `..._Background_Custom_Basic`.

## Why group and label must be filled today

`DEFAULT_TEMPLATE` is
`{group}/{category}/{character}/{stage}/{engine}/{name}_{Engine}_{label}_{id}`.

- Category, character, name and id come from the input image.
- Engine and stage can follow once the label starts with the engine.
- Group and label have no other source, so `resolve_prefix` raises an error.

## Target state (user direction, 2026-12-30)

> Ideally an upgrade eliminates all hard-coding that might have existed if it's present and in the cases where the workflow was much older, we need to handle that as well.  Ideally non of the fields need to be pre-populated into the prefix node at either generation time, conversion time or run-time.  That's the ideal state - but I understand if there are exceptions and we'd need to handle that somehow in the conversion and require certain things to be populated there IF we mush pre-populate some things we can't determine at runtime of the custom node.

Meaning:

- A converted, generated or freshly placed prefix node has the default layout
  and **blank** group, stage, label, engine and variant fields.
- The node works the values out itself when it runs.
- A filled field is an **override**, never a requirement.
- Conversion asks for a value only when the node provably can't derive it.

## What the node can see at run time (verified)

| Source | Available to the node? | Gives |
| --- | --- | --- |
| Input image path | Yes (`filename` input) | name, id, character, category (as today) |
| Server prompt (`hidden: PROMPT`) | Yes, a standard ComfyUI hidden input | Every node's `class_type` and inputs, including the model loader's model name, which gives the **engine** (a Python port of the JS `graphEngine`). |
| Workflow JSON (`hidden: EXTRA_PNGINFO`) | Yes, a standard hidden input (SaveImage uses it) | The whole graph, including `workflow.extra` |
| Workflow file path | **No**. On the live Sovereign Test page, `graphToPrompt()` carried `id`, `revision`, `nodes`, `extra` (`ds`, `frontendVersion`, VHS keys, `reroutes`) but no path; only the front end knows it (`activeWorkflow.path`, for example `workflows/ST Live.json`). | Needed for group, stage, label and variant |

The node currently declares no hidden inputs (`__init__.py` line 129).

So one small front-end hook is needed. When a prompt is queued, stamp the
workflow's saved path into `workflow.extra` (for example
`extra.st_source = "_custom/Curated/0_Edit/0b_Background/0b_Background_Basic.json"`).
This is metadata, not a prefix-node field. It applies to:

- the normal Run button;
- the ST Queue and ST Batch panels, which queue copies of other workflows
  and know each file's path.

Side benefit: the path is embedded in every saved PNG as provenance.

## Proposed direction (for the user's decision)

1. **Run-time derivation in the node (`naming.py`)**, used whenever a field
   is blank:
   - **engine**: from the prompt's model loader. If not found, use the
     label's first word, as today.
   - **stage**: from the folders between the set root and the file. Examples:
     - `_custom/Curated/0_Edit/0b_Background/x.json` gives
       `0_Edit/0b_Background`.
     - `_originals/Drakness/4_Wardrobe/armor/x.json` gives
       `4_Wardrobe/armor`.
     - For generated workflows, use the deploy folder layout (rules to be
       pinned down by the parity test below).
   - **label**: the file stem without the stage code and engine, for example
     `0b_Background_Basic` gives `Edit_0b_Background_Basic`.
   - **variant**: the existing filename-suffix parse (Basic, Bust,
     Relaxed-Front, ...).
   - **group** (user decision, 2026-12-30; see "Where the group comes
     from" below): a filled-in field, otherwise the workspace name as a
     slug (`Sovereign Test` gives `sovereign-test`). Generated workflows
     keep their group pre-populated from their set at deploy; nothing else
     needs one.
2. **Conversion (ST Upgrade, JS `upgradeWorkflow`, and Python `convert`)
   removes hard-coding** instead of preserving it:
   - set the layout to default and clear the literal template;
   - clear stage, label, engine and variant (blank means "derive");
   - clear the group too, so the workspace name applies. Generated
     workflows are not converted this way: deploy owns them and writes their
     set's group;
   - pad old 4-value nodes to 10 values (`prefixValues` already does this);
   - add a prefix node to standard workflows that have none (`_originals`
     0_Edit/1_Alpha).

   Python and JS share this one rule, which also removes today's mismatch for
   non-V2 generated-shape prefixes.
3. **Exceptions are explicit and reported at conversion.** The preview runs
   the same derivation. For each workflow, it lists:
   - what will be derived;
   - anything it can't derive, for example a file at the workflows root such
     as `ST Live.json` (no stage), or an unparseable name.

   Only those fields are written, and they are marked as overrides. The
   alternative is that the user renames or moves the file. Queued without a
   path (an API or other tool), the node falls back to the minimal
   `{category}/{character}/{name}_{Engine}_{id}` shape with a warning in its
   status output, instead of raising "Fill in ...".
4. **Generated workflows can follow later.** Deploy could stop writing fields
   once derivation reproduces them. Gate: a parity check over every deployed
   workflow (3,393 in Sovereign Test). For each one, compare the fields
   derived from its path against the fields deploy populated, and list every
   difference. If there are none, generation can stop populating; any
   differences are the real exceptions.
5. **One-off migration** of existing `_custom`, `_dynamic` and `_originals`
   nodes uses the conversion rule:
   - preview first, then back up;
   - never touch `_raw`, `_templates` or `_archive`;
   - only `_custom` has a repository mirror, which follows through the
     `align_customs` same-graph rule (`comfy_workflows.py` line 2620). Fix
     `_dynamic`, `_originals` and every other workspace-only `_` folder in
     place in the install. Never copy them, or any derived data, back to the
     repository (see "Workspace-only folders" below);
   - fix the two Curated saver-prefix slips in the same migration.

## Where the group comes from (user question, 2026-12-30)

> Let's think about where the group comes from today - during generation we do pull things like sovereign-female or sovereign-test or drakness as the group name when the generation happens - where does that come from?  Isn't it the name of the _set being deployed?  The other option with group is a fallback that uses the workspace name (lower case) with dashes instead of spaces - so in ViperUI workspace we'd fall back to viperui as the group name when converting older workflows?  At least it's something to derive from if we don't already know it - like at generation time.  So maybe there are times when it' ok to pre-populate it like when Sovereign Test has multiple deployments or Drakness only get's that character.  We'd want an approach that handles all 3 different cases.  How does that change the plans

**Today (verified).** Yes, the group is the set folder:
`data/art/_sets/<group>/[<division>/]<hero>/...`.

- `source_naming.parse` reads it (`tools/generators/source_naming.py`
  line 121). `output_dir` is `<group>/<install_dir>`, and generation writes
  that into the SaveImage prefix (`comfy_workflows.py` line 1562).
- Deploy's `sync_fields` (`v2_workflows.py` line 255) then copies the
  group, stage, label, engine and variant from that prefix into the node.
  So a generated workflow always knows its group; it is pre-populated from
  the set.
- Nothing does this for hand-made workflows.

The nine sets are `angel-primes`, `drakn-bound`, `drakn-sisters`,
`elder-dragons`, `sovereign-dawn`, `sovereign-females`,
`sovereign-males`, `sovereign-territories` and `sovereign-test`.

Two corrections to the question's examples:

- Drakness's group is `drakn-sisters`, not `drakness`. Its home rule is
  `drakn-sisters` limited to the hero Drakness.
- Viper UI is not a no-home case. `homes` gives it, Viper VUI and plain
  ComfyUI the `sovereign-females` home, so they would get
  `sovereign-females`, not `viperui`.

**Decision (user, 2026-12-30).** A group is pre-populated only where it
is known when the workflow is made; everything else uses the workspace
name:

> Yes, the curated is for females - but that workspace is sovereign test - so a conversion would use that.  Only the Female pre-generated ones would use sovereign-females since that's know when deploying them and they are pre-generated with that already.  So, it feels like maybe group does need to be pre-generated in some cases and if blank from an older one, we use the workspace name rule.

This replaces the earlier three-case proposal (hero-to-group map,
`defaultGroup`, never-guess rule), which is withdrawn.

| Workflow | Group | Who sets it |
| --- | --- | --- |
| Generated (any set, in any workspace) | Its set, for example `sovereign-females` for Female workflows in Sovereign Test, `drakn-sisters` in Drakness | Deploy, from the set (as today) |
| Hand-made or older, converted by ST Upgrade or deploy `convert` | Blank, so the node uses the workspace name | The node at run time |
| A field the user fills in deliberately | That value (an override) | The user |

What the workspace name gives for converted and hand-made workflows:

| Workspace | Group | Same as its set? |
| --- | --- | --- |
| Sovereign Test (`_custom/Curated`, `ST Live`) | `sovereign-test` | It is one of its sets; Female generated work stays `sovereign-females` |
| Sovereign Females, Sovereign Males, Angel Primes, Drakn Sisters, Drakn Bound, Sovereign Territories, Elder Dragons | `sovereign-females`, `sovereign-males`, `angel-primes`, `drakn-sisters`, `drakn-bound`, `sovereign-territories`, `elder-dragons` | Yes |
| Drakness | `drakness` | No (its generated work is `drakn-sisters`) |
| Sovereign Dawn Series | `sovereign-dawn-series` | No (`sovereign-dawn`) |
| Viper UI, Viper VUI, ComfyUI | `viper-ui`, `viper-vui`, `comfyui` | No (`sovereign-females`) |

So hand-made outputs in Drakness, Sovereign Dawn Series and the Viper and
plain ComfyUI installs land in their own workspace-named group folder,
next to (not mixed with) the generated set folders. That matches the
rule: the group says where the work was made when no set made it.

**How the node knows the workspace name.** The node runs in the ComfyUI
server and cannot see `workspaces.json`, and install folder names do not
always match workspace names. `comfy-nodes --apply` (and deploy, which
already publishes `engineChoices` per install) writes the workspace name
into a small per-install file next to the node; the node slugs it (lower
case, spaces to dashes). If the file is missing, the node falls back to
the install folder's name, with a warning in its status output. This is
install configuration, not a workflow field.

**Effect on the plan:**

- Generation and deploy need no change: generated workflows keep their
  set's group (step 4's parity check covers them; step 4 can stop
  populating stage, label, engine and variant but keeps the group).
- Conversion never asks for a group: it clears it.
- New work: the per-install workspace-name file, the slug rule and its
  fallback, and tests for a generated workflow (keeps its set), a
  converted one (workspace name) and an override.
- `females` (today's literal Curated folder) is not a set name and goes
  away; Curated outputs move to `sovereign-test`.

## Node layout: basic and advanced inputs (user direction, 2026-12-30)

> Is group the only required field then now?  And potentially we need fallback things like Unknown and id ... but other values are optional.  We'll want to add in a note or something in the GUI to organize them by required fields and have the "show advanced inputs" where the optional fields would then be exposed.  So some additional work on the custom node.  That will make it more clear in how things are organized on the custom node and in reality, I likely never would use the advanced inputs and they'd always be blank - and in existing cases where we pre-generate and populate those items we'd remove that and go with all the dynamic parsing.  Make sense?

Under the target, nobody has to fill in any field. Group is the only one
generation still fills in (from the set); left blank, it becomes the
workspace name. Everything else is derived or has a default.

| Input | Shown | Blank or default means |
| --- | --- | --- |
| `filename` (link from the loader) | Always | Required link, not a field |
| `layout` | Basic | `Default` (generated and converted workflows) |
| `group` | Basic | The workspace name; generated workflows carry their set |
| `custom_template` | Advanced (or only while `layout` is Custom) | Unused unless Custom |
| `fallback_name` | Advanced | `Unknown` when the image name has no name |
| `fallback_id` | Advanced | Blank: no ID, as today |
| `stage`, `label`, `variant` | Advanced | Derived from the queue-time path stamp |
| `engine` | Advanced | Derived from the prompt's model loader |
| `character` | Advanced | The input image's folder, as today |

Node work this adds:

- Mark the advanced inputs so the frontend hides them behind its
  "show advanced inputs" toggle. Verify the installed frontend supports
  an `advanced` input option first; if not, the node's web extension
  collapses them into an "Advanced" group itself.
- A short description on the node: "Group is the only field you might set;
  leave the rest blank."
- Keep the input order unchanged, so saved `widgets_values` stay in place
  (moving an input between basic and advanced must not reorder it).
- Generation and deploy stop populating stage, label, engine and variant
  (step 4, after the parity check); they keep populating group.
- The path stamp must reach every queue route: the standard Run button,
  ST Queue, ST Batch and the command-line batch. Otherwise the advanced
  fields would be needed again.

## Default layout (user direction, 2026-12-30)

The reference output maps onto the existing **"Category and character
folders"** preset (`naming.py` line 18), which is `DEFAULT_TEMPLATE`:

| Part | Value |
| --- | --- |
| `{group}` | `sovereign-females` |
| `{category}` | `Models` |
| `{character}` | `lora_cross` |
| `{stage}` | `4_Wardrobe/showcase/celestial/Skin-Ascended` (the variant is the last stage folder, because the template has no `{variant}`; the node already does this) |
| `{engine}` | `firered` |
| file | `{name}_{Engine}_{label}_{id}` |

**Today (verified):**

- The node's `layout` defaults to `Custom` (`__init__.py` line 136), with
  the same text as that preset (`DEFAULT_TEMPLATE`). So the output is the
  same, but the drop-down says Custom.
- Deploy's `convert` (`v2_workflows.py` lines 371 and 375) and
  `make_template` (line 451) also write `Custom`; JS `upgradeWorkflow`
  does the same. So every generated and converted workflow shows Custom.
- The edit-to-Custom logic exists: `web/preset_sync.js` switches the
  drop-down to Custom when the shown pattern is edited, keeps the edit,
  and brings a typed Custom text back when Custom is picked again. It is
  covered by `tests/preset_sync.test.mjs`. Picking Custom with no typed
  text keeps the current preset's pattern, so Custom starts from the
  standard one. No new work is needed for that behavior.

**Changes for the plan:**

- Make the "Category and character folders" preset the node's default
  `layout`, and consider renaming it "Standard" (keep the old name as an
  alias so saved workflows still resolve).
- Deploy, `convert`, `make_template` and JS `upgradeWorkflow`/compose write
  the preset name, not `Custom`, with blank fields. Saved workflows that
  say Custom with that exact text are rewritten to the preset by the
  one-off migration (step 5). Other Custom templates (the hard-coded
  `females/{name}/...` kind) are also replaced by the preset, as step 2
  says, and the preview lists each replaced template so nothing changes
  silently.
- The parity check (step 4) confirms the derived stage, with the variant
  as its last folder, reproduces today's folders for every deployed
  workflow.

## Variant placed once (user question, 2026-12-30)

> Is there also logic to handle if the variant is inserted into the folder structure somewhere that it's not part of the {stage} so we don't double dip on that value?

**Yes, mostly (verified in `naming.py` `workflow_values`, line 202, and
`split_engine`, line 182; tested by
`test_engine_and_variant_are_fields_of_their_own_and_appear_once`):**

- The variant is its own field. `{stage}` gets it as its last folder
  only when the template has no `{variant}`. A template with `{variant}`
  anywhere ("Variant below engine", or any Custom placement) gets it
  only there.
- An empty variant leaves no empty folder or separator (`EMPTY_VARIANT`).
- An older node whose stage holds the engine folder and the variant after
  it (`themes/qwen21/Alchemist`) has both taken out of the stage and
  placed once.

**One gap (reproduced read-only):** if the stage field already ends with
the variant and the variant field is filled too, a template without
`{variant}` doubles it:
`4_Wardrobe/showcase/celestial/Skin-Ascended/Skin-Ascended`. (With
"Variant below engine" the stage keeps it and `{variant}` adds it again
below the engine.) Deploy fills the two fields separately, so generated
workflows don't hit this, but a hand-typed stage or a derived stage could.

**Plan addition:** when the stage's last folder equals the variant
(case-insensitive), strip it from the stage before placing the variant,
so it appears once for every template. Add that case to the existing
test. The run-time derivation must likewise produce the stage without the
variant and the variant on its own.

### Decision: variant always separate from stage (user direction, 2026-12-30)

> Great - we'll just have to make sure we cover this when we re-generate everything and make all those fields blank so it's all handled dynamically and the rules are appropriate.  If that means we should always split out {variant} from the {stage} as the rule at runtime we can do that - but that may also mean we need to re-do all the pre-selected items to include {variant} where it would have shown up in {stage} already.  If that makes sense.  Then we eliminate the change of duplication consistently and that a conversion would also handle that as well.  If that makes sense.

It makes sense. It replaces the strip-on-match patch above with one rule:

1. **`{stage}` never holds the variant.** At run time the variant is always
   its own value: derived from the path stamp, filled in by hand, or split
   from an older stage by `split_engine`. If a stage's last folder
   still equals the variant, that folder is removed. The hidden rule
   "a template without `{variant}` appends it to the stage"
   (`workflow_values`, line 217) is retired.
2. **Every preset names `{variant}` where it shows up today**, so output
   paths don't change. Today only "Variant below engine" names it:

   | Preset | New template (changed part) |
   | --- | --- |
   | Character folder, person file | `{character}/{stage}/{variant}/{engine}/...` |
   | Character folder and file | `{character}/{stage}/{variant}/{engine}/...` |
   | Category and character folders (default) | `{character}/{stage}/{variant}/{engine}/...` |
   | Person folder | `{name}/{stage}/{variant}/{engine}/...` |
   | Variant below engine | unchanged (`{engine}/{variant}/`) |
   | Engine before stage | `{engine}/{stage}/{variant}/...` |
   | Engine first | `{character}/{stage}/{variant}/...` |

   `EMPTY_VARIANT` already drops the folder and its separator when the
   variant is empty, so workflows with no variant are unaffected. The
   user's reference output
   `...\4_Wardrobe\showcase\celestial\Skin-Ascended\firered` comes out the
   same.
3. **Older Custom templates with no `{variant}`.** At run time the node
   inserts `/{variant}` after `{stage}`, which matches today's output. ST
   Upgrade and deploy `convert` write that template into the workflow, so
   the saved text shows where the variant goes. Because of the
   edit-to-Custom logic, a converted template that matches a preset
   should show that preset instead of Custom.
4. **Where the variant comes from.** The variant stays an optional
   advanced input. Its value comes from one of these, first match wins:
   1. the advanced field, if someone fills it in (an override, as with
      every other field);
   2. the run-time derivation from the path stamp;
   3. nothing, which leaves no variant folder.

   "Fields blank" means regenerated and converted workflows save empty
   stage, label and variant fields (only the group is kept for generated
   workflows). For those, the variant comes from the derivation. Either
   way, there is only one variant value, and rule 1 removes it from the
   stage, so it can't appear twice. The parity check must compare whole
   resolved paths before and after, not only field values.
5. **Tests:**
   - each preset with and without a variant;
   - a stage ending in the variant plus a filled variant field;
   - a filled variant field taking priority over a different derived variant;
   - an older Custom template without `{variant}`;
   - a conversion that writes the normalized template;
   - the existing `test_engine_and_variant_are_fields_of_their_own_and_appear_once`,
     updated to the new templates.

## Open questions for the user

1. Answered (2026-12-30): generated workflows keep their set's group;
   converted and hand-made ones use the workspace name.
2. Answered (2026-12-30): yes; the user clears and archives older images
   by hand, so outputs may move under these rules:

   > Yes, it's ok for new images to change locations - I'll be clearing our and archiving older images as we get started, so if things change locations based on these rules it's fine.  I'll deal with that manually.
3. Answered (2026-12-30): `_dynamic` is workspace-only; see below.
4. Answered (2026-12-30): today's order, the variant as the last stage
   folder before the engine (option a). The user's reference output:
   `sovereign-females\Models\lora_cross\4_Wardrobe\showcase\celestial\Skin-Ascended\firered`.
   See "Default layout" below.

   > If you look at the drop-down selections I believe the current custom node aligns to one of the pre-selected items and I've tested many in sovereign test and what I was wanting was one that aligned to B:\Comfy-Desktop\ComfyUI-Outputs\Sovereign Test\sovereign-females\Models\lora_cross\4_Wardrobe\showcase\celestial\Skin-Ascended\firered as the default - and instead of pre-selecting custom, we should be using a standard one and custom should match that as a starting point for me to pick from.  I also think we have logic if I pre-select any and then update it, it becomes custom - but if that's not there, that's more work to add to the plan.
5. Answered (2026-12-30): yes, generated workflows stop carrying every field
   except group, once the parity check passes.

## Workspace-only folders (user direction, 2026-12-30)

> Yes, I have many _ directories that are workspace only files to never be copied back to the repo ... that's all part of our agreement if I write things that I don't want stored back.  Only a few areas can be pulled back to the repo.

Current pull scope, from `workflows/README.md` (lines 29, 151, 175, 598 and
644):

- `pull` mirrors only the workspace's `_custom` folder.
- `pull --only templates` handles ST templates.
- `pushOnly` workspaces (Viper) are refused.

The future work must keep that boundary:

- Run-time derivation and ST Upgrade conversion read and edit workflows in
  place in the install.
- The migration and parity reports may summarize counts and paths in
  ignored `tmp\`, but must not copy prompts or workflows from workspace-only
  folders into tracked files.
- Repository test fixtures must be synthetic, not copies of `_dynamic` or
  `_originals` workflows.

## Suggested future-branch task (not yet added to any plan)

> SC-next: Field-free prefix node. The node derives engine (from the prompt's
> model loader), stage, label and variant (from a queue-time
> `workflow.extra.st_source` path stamp) and group (the workspace name as a slug, from a per-install file written by
> `comfy-nodes --apply` and deploy) whenever a field is blank. Generated
> workflows keep their set's group, written at deploy. Filled fields become overrides.
> ST Upgrade and deploy `convert` share one rule:
> - remove literal templates and clear fields, group included;
> - pad 4-value nodes;
> - write a template that names `{variant}` (inserted after `{stage}` when
>   missing); `{stage}` never holds the variant, and every preset names
>   `{variant}` where it shows up today;
> - add a node where missing;
> - report and require only the fields that can't be derived.
>
> A preview-first, in-place migration covers `_custom`, `_dynamic` and
> `_originals` (only `_custom` is mirrored to the repository) and
> fixes the two Curated saver-prefix slips. Tests:
> - `naming.py` derivation cases (Curated, 9_Heroes, Drakness, root-level
>   file, no path stamp);
> - JS/Python conversion parity fixtures;
> - a parity report over the deployed Sovereign Test workflows that compares
>   derived fields with populated fields.
