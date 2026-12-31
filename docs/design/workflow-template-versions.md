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
| V3 | `..._V3.json` (planned) | V2 plus the swap nodes, ST Prompt and ST Prompt Swap ([runtime swap nodes](art-prompt-slots.md#runtime-swap-nodes-proposal-december-31), SC15). |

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
| TV-Q2 | How do side-by-side copies differ in name and output path: a version folder (`v3/`), a file suffix, or a field the prefix node shows? | Decide with the first candidate stage in Sovereign Test. |
| TV-Q3 | Where is the active pair recorded: `workspaces.json`, a templates registry, or the published `st-engine-choices.json` for the ST tabs? | One record that the generator, deploy and the ST tabs read, with a test that at most two versions are active. |
| TV-Q4 | Does a candidate need every stage template, or only the stages under test? | Only the stages under test; a stage without a candidate template uses the baseline. |
