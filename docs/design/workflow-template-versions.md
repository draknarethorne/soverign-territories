# Workflow template versions

**Status:** proposed (user direction, December 31, 2026). The pattern
below is agreed; the details marked open are settled as the V3 work
reaches them. The tasks are SC17 in the
[ST ComfyUI tools plan](../plans/2026-12-30-st-comfyui-tools.md#sc17-template-versions),
which keeps the user's words.

## Purpose

ComfyUI stage templates change generation by generation as new ST nodes
arrive. Supporting every generation at once would multiply the
pre-generated workflows and the code paths. This document sets how many
template versions are supported at a time, how a new one is tried out,
and how an old one is retired.

## Versions

A template version is one generation of the ST stage templates in
`workflows/_templates/` together with the ST nodes its graphs need.

| Version | Files | Graph |
| --- | --- | --- |
| V1 | `ST?_<Engine>_<Stage>.json` (no suffix) | Standard ComfyUI nodes: `LoadImage`, a fixed `SaveImage` prefix. |
| V2 | `..._V2.json` | ST Load Image and ST Filename Prefix (the [field-free prefix node](st-filename-prefix.md)). |
| V3 | `..._V3.json` (first: `ST2_Qwen21_Edit_V3.json`) | V2 plus the swap nodes, ST Prompt and ST Adaptations ([runtime swap nodes](art-prompt-slots.md#runtime-swap-nodes-proposal-december-31), SC15). Built from the V2 twin by `v3_templates.py` (`v2_workflows.py templates`) through `upgrade_to_v3`; deploy holds it back from non-v2 workspaces like V2. |

## The two-version rule

At most two versions are active at a time:

- The **baseline** is the default everywhere: the generator, deploy,
  ST Upgrade and the ST tabs use it unless told otherwise. Every install
  runs it.
- The **candidate** is the next version under test. It is opt-in only:
  used where the user asks for it, normally in Sovereign Test and for
  selected stages (for example `0_Edit`), side by side with the baseline.

Anything older is archived. Adding a new candidate archives the version
before the baseline, so the window stays at two: when V4 work starts, V2
is archived, V3 is the baseline and V4 is the candidate.

## Lifecycle

1. **Add a candidate.** Build `..._V<n>.json` templates for the stages
   being tested. Archive the version older than the baseline, if any
   (templates, generator and deploy paths, and node types used only by it).
2. **Test.** Generate or upgrade candidate workflows only where the user
   asks, normally in Sovereign Test. Other installs stay on the baseline.
3. **Promote.** When the user accepts the candidate, it becomes the
   baseline. Regenerate and redeploy every install on it (with a parity
   report, as in SC13), and upgrade hand-made workflows with ST Upgrade
   or `convert`. The old baseline stays active, now unused by default,
   until the next candidate starts.
4. **Archive.** Archived templates move with `git mv` to the template
   archive, `workflows/_archive/templates/` (TV-Q1); the next template
   deploy removes their workspace copies after
   a backup, as it already does for retired templates
   ([workflows README](../../workflows/README.md#stage-templates)). Node
   types used only by an archived version are removed in the same pass,
   with no legacy aliases (SC13-D19).

## Upgrading older workflows (always supported)

Archiving a version retires its templates, not the ability to upgrade
workflows built on it. This rule holds for every version, active or
archived (the user, December 31):

- **ST Upgrade upgrades any older workflow in place**, whatever its
  generation: a standard original (V1 or older), a text-to-image one, an
  early V2 saved under the old `STPOC` node names, a V2 node with older
  fields, or a current one. A hand-curated workflow found later, inside
  or outside the installs, can always be opened and upgraded.
- **What is brought forward:** its prompts, its input image and the
  values the conversion rule names (denoise, image size where the
  workflow sets its own, a prefix node's preset and fallbacks). Anything
  else may be rearranged or reset to the baseline's form: node layout,
  the prefix node's fields (blank, named from the path at run time) and
  node types.
- **Old node types are recognised, never registered:** the upgrade and
  conversion code renames them before converting (SC16a), so no legacy
  alias comes back as a loadable node.
- **The generator and ST Upgrade share one rule:** `v2_workflows.convert`
  and deploy, and ST Upgrade's `compose.js`, convert the same shapes to
  the same result. Each version's conversion lives in that shared rule,
  with tests for every generation it accepts.
- **One-time conversions are labelled as such.** A bulk pass over
  hand-made folders (such as the SC13k `v2_workflows.py inplace` run)
  converts what exists at that moment; it is recorded in the plan as a
  one-time migration. Deploy updates generated workflows on every run but
  never touches hand-made `_` folders, so a workflow added there later is
  upgraded with ST Upgrade, or in bulk from the command line with
  `bin\st-upgrade.cmd -w "WS" [FOLDER ...]` (SC16c: preview unless
  `--apply`, the same backups as ST Upgrade), not by deploy.

## Generation and deploy

- The generator builds baseline workflows by default. A workspace (and,
  within it, a stage) may ask for the candidate instead, or for both
  side by side. Both versions are never pre-generated everywhere.
- Side-by-side copies are separate workflow files, and their outputs
  never share an output folder (the
  [prefix design](st-filename-prefix.md) rule that no two workflows write
  to one folder).
- The baseline's templates are the source the generator clones. Today V2
  is still built from the V1 masters and deploy converts generated V1
  workflows to V2; archiving V1 makes the V2 templates the masters.

## V3 default engine: Qwen21

Decided December 31 (user; words in the
[SC17 source](../plans/2026-12-30-st-comfyui-tools.md#sc17-source-verbatim)).
Each version has one default engine. Its workflows sit at the stage
folder's root, and every other engine's sit in an engine subfolder. V2's
default stays Qwen. V3's is **Qwen21**: V3 workflows are generated on
Qwen21 at the root, and Qwen stays available in its own subfolder like
any other engine. The V3 Edit candidate is therefore built on the Qwen21
template (`ST2_Qwen21_Edit_V3`), not on Qwen's.

- The generator writes the default engine's workflow in the main (stage)
  folder. Qwen, when generated in V3, is an ordinary engine like FireRed
  and the others: an engine subfolder, pre-generated or composed at queue
  time under `engineChoices`, from its own stage template.
- Composed engine copies start from the version's default-engine
  workflow, and their path stamp and the engine rendering's workflow name
  come from it. In V3 this is the Qwen21 workflow, not the Qwen one.
- Output paths keep their engine folder (every preset has `{engine}`),
  so the shift moves workflow files, not outputs. The regeneration's
  parity report lists every move.
- ST Upgrade never changes a hand-made workflow's model: a Qwen workflow
  upgraded to V3 stays on Qwen.
- Work: [SC17f](../plans/2026-12-30-st-comfyui-tools.md#sc17-template-versions).

**The standard engine becomes per version.** The engine registry
(`workspaces.json` `engines`, the user's "catalog of engines") is where
the standard engine is recorded and everything is driven from it
(user, December 31). Today one engine is
`standard` for everything (`workspaces.json` `engines.qwen.standard`,
published as `engines.js` `standard` and `source_naming.STANDARD`). While
V2 and V3 are both active, a workspace such as Sovereign Test holds Qwen
main-folder workflows (V2) beside Qwen21 main-folder workflows (V3), so
every reader must take the standard engine of the workflow's own version
(recorded with the active pair, TV-Q3), never one global value. Found by
a code search on December 31; each must be covered. The record is in place
(December 31): the `versions` block replaced `engines.qwen.standard`,
`source_naming.engine_registry` publishes `standardByVersion`, `baseline`
and `active` in `engines.js`, and `engine_dirs(engine, version)` gives each
version's folders. `standard` and `STANDARD` still name the baseline's
engine until each reader below takes its workflow's version. A
workflow's version is read by one rule, `workflow_version(wf, versions)`
(the template's `extra.st_version` stamp, else V3 when the graph holds ST
Prompt, else the baseline), and its standard engine by `standard_engine`
([workflow stamps](st-comfyui-panels.md#workflow-stamps)):

| Where | Assumes Qwen today | V3 needs |
| --- | --- | --- |
| Generator and `engineChoices` check | "pregenerate must include qwen (Qwen stays the stored default)" | The version's standard engine is pre-generated; Qwen is an ordinary engine choice. |
| `compose.js` (ST Queue, folder queue, command-line batch) | `STANDARD`; composed copies start from the Qwen workflow; names rewritten from `_Qwen_`; `qwenPath`/`enginePath` | Start from the version's standard workflow and rewrite its own engine word; place Qwen in its subfolder like FireRed. |
| ST Queue engine ticks and job planning | `ORIGINAL = ENGINES.standard` is the untouched engine; pre-ticks follow `preselect` | The untouched engine is the version's standard; Qwen21 pre-ticked for V3. |
| ST Jobs | `ORIGINAL` is the engine shown without a folder | Per version. |
| ST Upgrade | Offers `STANDARD` plus composed engines; rebuilds on `qwenTemplates` | Version-aware templates (`ST2_Qwen21_Edit_V3`); a hand-made workflow keeps its own model. |
| `st-engine-choices.json` | `qwenTemplates` | Templates and standard engine per version. |
| Path stamp and engine rendering | A composed copy is stamped with its Qwen source; `render` takes the Qwen-named stem | The standard workflow's path and stem (renamed in code and docs). Proposed (Q-095bbee8af3a-11): `render` takes the scene name, read by one shared `scene_of(path)` that also handles short names. |
| `batch_queue.py`, `jobs.py` | `ORIGINAL = STANDARD` | Per version. |
| Tests | Fixtures name `Qwen` paths and `_Qwen_` stems | Cases for a V3 Qwen21-main folder beside V2. |
| Workflow names | Generated names carry the engine word (`Female_Qwen_…`) | Direction (user, December 31): generated workflows are eventually free of engine and version words (AT30 short names), and the ST tabs handle the engine and version; only output files carry the engine, which the prefix node takes from the model. V3 is the first version to take short names, so a later default change renames nothing. Beacon's earlier `_V3` name-word proposal is withdrawn. Adoption still follows the AT30 deeper audit (`prefix_audit.py` writes a per-rule `-at30.md` report) and the user's review of it. Built January 1 (user: "go ahead and I'll review after"): `make --version V3` writes V3 workflows with short names under `workflows/_v3/<set>/<Hero>/<source folders>/<engine folders>/`, keyed by path; V2 names are unchanged. |

## The ST tabs

- ST Queue and ST Upgrade offer a version choice beside the engine. It
  defaults to the baseline and lists the candidate only when its
  templates and nodes are installed.
- One ST node package serves both active versions. A node change must
  keep the baseline's saved workflows working until the baseline is
  archived.

## Open questions

| ID | Question | Current lean |
| --- | --- | --- |
| TV-Q1 | Where do archived templates go? The user said `_templates/_archive`; retired templates have so far gone to `workflows/_archive/templates/`. | Decided December 31 (user): the repo's `workflows/_archive/templates/`; deploy removes the install copies after a backup, so installs list only the active pair. |
| TV-Q2 | How do side-by-side copies differ in name and output path: a version folder (`v3/`), a file suffix, or a field the prefix node shows? | Lean (user direction, December 31): no version or engine word in a generated name. V2 keeps today's `<Hero>_<Engine>_…` names and V3 takes AT30 short names, so the two never share a file name in a workspace folder; the version is read from the `extra.st_version` stamp and the engine from the engine folder, else the version's standard engine. Needs the generated repository folders keyed by path rather than file name (short names repeat across heroes and engine copies). Decided after the AT30 deeper audit. January 1: V3 got a separate path-keyed tree, `workflows/_v3/` (`v3_workflows.py`), leaving V2 untouched; the user reviews short names afterwards. `deploy --version V3` (`v3_deploy.py`) puts each beside its V2 twin, with no version folder (Q-3747a11e71cd-10); the ST tabs read the stamp. |
| TV-Q3 | Where is the active pair recorded: `workspaces.json`, a templates registry, or the published `st-engine-choices.json` for the ST tabs? | Agreed by Harbor and Beacon on December 31 (the [sync thread](../collab/2026-12-22-harbor-beacon-sync/README.md)): one top-level `versions` block in `workspaces.json`, for example `{"baseline": "V2", "active": ["V2", "V3"], "V2": {"standard": "qwen"}, "V3": {"standard": "qwen21"}}`. The generator, deploy and the ST tabs read it, and the published registry adds `standardByVersion`. Tests check that at most two versions are active and that each active version has exactly one standard engine. Implemented December 31 (`workspaces.json`, its schema and `source_naming.engine_registry`); V2 output paths unchanged (prefix audit compare on Sovereign Test: 0 changed). |
| TV-Q4 | Does a candidate need every stage template, or only the stages under test? | Only the stages under test; a stage without a candidate template uses the baseline. |
