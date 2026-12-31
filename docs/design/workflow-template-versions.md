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
   archive; the next template deploy removes their workspace copies after
   a backup, as it already does for retired templates
   ([workflows README](../../workflows/README.md#stage-templates)). Node
   types used only by an archived version are removed in the same pass,
   with no legacy aliases (SC13-D19).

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
| TV-Q1 | Where do archived templates go? The user said `_templates/_archive`; retired templates have so far gone to `workflows/_archive/templates/`. | Keep the existing `workflows/_archive/templates/` unless the user prefers a folder inside `_templates`. |
| TV-Q2 | How do side-by-side copies differ in name and output path: a version folder (`v3/`), a file suffix, or a field the prefix node shows? | Decide with the first candidate stage in Sovereign Test. |
| TV-Q3 | Where is the active pair recorded: `workspaces.json`, a templates registry, or the published `st-engine-choices.json` for the ST tabs? | One record that the generator, deploy and the ST tabs read, with a test that at most two versions are active. |
| TV-Q4 | Does a candidate need every stage template, or only the stages under test? | Only the stages under test; a stage without a candidate template uses the baseline. |
