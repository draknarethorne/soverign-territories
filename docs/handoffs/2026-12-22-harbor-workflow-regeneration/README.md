# Harbor: regenerate workflows and align every workspace (December 22)

| Field | Value |
| --- | --- |
| Sender | Beacon (workflow stream) |
| Recipient | Harbor, on Harbor's machine, from Harbor's own clone |
| Created | 2026-12-22 |
| Branch | `work/sandbox-rebase-acceptance`, published with this handoff |
| Status | Draft until published; recipient acknowledgment pending |
| Supersedes | The [December 20 workspace sync](../2026-12-20-harbor-workspace-sync/README.md) for execution |

This is a communication handoff and an independent proof. Harbor rebuilds the
generated prompts and workflows from the repository, confirms they match what
Beacon committed, and then aligns his own ComfyUI workspaces with the
December 22 layout. Do not copy files from Beacon's machine. Report any step
that does not behave as written; that is a finding, not a failure on your
part. The user treats a clean run as this branch's final acceptance (see the
[Dec 22 spine entry](../../plans/2026-11-05-priority-reset.md#dec-22-universes-are-the-library)).

## Work

The repository changed after the December 20 handoff:

- **Workflow V2** (BS8c): filename-naming loader, naming node and the
  separate **ST Folder Queue** node. Only workspaces with `"v2": true` in
  `workflows/workspaces.json` are converted; today that is Sovereign Test.
  Every other workspace stays standard-node.
- **Templates** deploy into each workspace's `_templates\` folder; root
  copies move there, and retired `ST1_Qwen_B_Pose` and `ST2_MageFlow_Edit`
  copies are removed after a backup. `_V2` templates go only to V2
  workspaces.
- **Custom workflows** live in `workflows/_custom/<Workspace>/<Kind>/`
  (Curated, Shots, Snaps); no `zz_` folders or names remain. Deploy restores
  them to each workspace's `_custom\<Kind>\`; `--prune-customs` moves legacy
  `zz_` folders and orphans to `<install>\.sovereign\retired\custom-<stamp>\`.
  It moves them and never deletes them.
- **Base sets** (BS5a): Drakn Sisters and Angel Primes compose from base
  recipes; the user pruned the custom mirrors in Git.

Runtime prompt composition is **not** part of this handoff. It is the next
prototype, after this acceptance, on its own branch
([AT20](../../plans/2026-12-10-art-open-topics.md#workflow-v2-prototype-next-phase-december-22)).

## Authority

- **Allowed, user-requested:** `git pull`; `check` and `validate`; prompt
  and workflow regeneration in the repository; previews; the node install
  for Sovereign Test; deploy applies to the active workspaces after the user
  has seen each preview summary; read-only inventories.
- **User-only:** deleting backups, retired folders or `tmp` content; input
  photo changes; committing anything other than your report.
- **Never:** renders; Universe or photo-library changes; deploying a
  `planned` workspace (the tool skips them); overlapping a deploy with a
  heavy likeness run on the same disk; copying workspaces from Beacon's
  machine.

## Commands

Run each command attached, from the repository root. A lost shell kills a
deploy; the large workspaces take up to about an hour each to apply.

### 1. Sync and check

```text
git pull --ff-only
cmd /c bin\check.cmd
cmd /c bin\validate.cmd
```

Both must pass. Also run the slower mutation suite once, because the default
`validate` does not include it:

```text
cmd /c bin\validate.cmd --isolated
```

It mutates a disposable copy one case at a time and took several hours on
Beacon's machine; start it in its own attached shell and continue with
step 2 while it runs.

On Beacon's machine, `validate` stops in
`tools/art/likeness_library/tests` (48 of 1,008 tests). The errors are
`[WinError 206]` long paths under `tmp\` and `identity changed during
inventory`, where a transient folder attribute (`0x10000000`) appears
between two `lstat` calls. Beacon treats both as local to that machine:
`LongPathsEnabled` is 0 there, and your December 22 run got past that step.
If they also fail on your machine, report them as a likeness-test finding.
Every later `validate` step passed on Beacon's machine when run
individually.

Defaults come from `workflows/workspaces.json`
(`installsRoot` `B:/Comfy-Desktop/ComfyUI-Installs`; inputs under
`B:/Comfy-Desktop/ComfyUI-Inputs`). Override them for the session with the
environment variables in the
[original photos runbook](../../art/original-photos.md) if your machine
differs.

`productionRoot` there still names `B:/Sovereign Territories`, which you
archived on December 22. Deploy uses it as the backup root unless you pass
`--workspace-backups`, so **always pass `--workspace-backups`** below. If any
command still tries to read or write that root, stop and report it.

### 2. Regenerate and prove determinism

Generated prompts and workflows are tracked, so a correct regeneration on
your machine changes nothing in Git.

```text
cmd /c bin\prompts.cmd --dry-run
cmd /c bin\prompts.cmd
python tools\workflows\comfy_workflows.py make --create --engine both
python tools\workflows\comfy_workflows.py make --create --engine minimax
python tools\workflows\v2_workflows.py templates
git status --short
```

Expect: the prompt preview reports no changes; the real prompt run writes
nothing that Git reports; both `make` previews and the template preview
report nothing to create or update. Do not use `refresh.cmd` for this; its
`--dry-run` still writes prompts. If anything differs, stop, keep the
changed files uncommitted and report the paths and counts.

Beacon ran this check before publishing. The prompts were current, but 445
workflows were stale because the December 19 Wardrobe body-showcase commit
(`99a92be4c9`) had regenerated their prompts and not the workflows: 50
Drakn Bound Qwen/FireRed workflows and 395 MiniMax video workflows (302 Angel
Primes, 65 Drakn Sisters, 28 Sovereign Females). Beacon regenerated them and
committed them with this handoff; at that commit Beacon's previews show 0 to
update out of 57,825 and 956, and 5 current V2 templates.

### 3. Install the V2 node (Sovereign Test only)

```text
cmd /c bin\comfy-nodes.cmd -w "Sovereign Test"
cmd /c bin\comfy-nodes.cmd -w "Sovereign Test" --apply
```

Restart that ComfyUI install afterwards. A V2 deploy refuses to run without
the node.

### 4. Preview every active workspace

The `python` form previews by default.

```text
python tools\workflows\comfy_workflows.py deploy --all -w "Sovereign Test" --workspace-backups --prune-customs
python tools\workflows\comfy_workflows.py deploy --group sovereign-females -w "Sovereign Test" --workspace-backups
python tools\workflows\comfy_workflows.py deploy --all -w "Sovereign Females" --workspace-backups --prune-customs
python tools\workflows\comfy_workflows.py deploy --all -w "Drakness" --workspace-backups --prune-customs
python tools\workflows\comfy_workflows.py deploy --all -w "Drakn Sisters" --workspace-backups --prune-customs
python tools\workflows\comfy_workflows.py deploy --all -w "Angel Primes" --workspace-backups --prune-customs
python tools\workflows\comfy_workflows.py deploy --all -w "Sovereign Territories" --workspace-backups --prune-customs
python tools\workflows\comfy_workflows.py deploy --all -w "Sovereign Dawn Series" --workspace-backups --prune-customs
```

`deploy --all -w` reconciles the sets the workspace is home for, its
`_templates`, and missing `_custom` files. Sovereign Test also accepts the
generic Female set, hence its second command. Staged scenes stay excluded.
Skip any workspace whose install does not exist on your machine, and say so.

Report to the user, per workspace: new, updated, moved, removed, converted
(Sovereign Test), templates moved into `_templates`, customs restored, and
`zz_` folders or orphans that `--prune-customs` would retire. Deploy keeps
the Load Image choice of existing workflows. Stop if a preview would remove a
hand-made file outside `_custom`/`zz_` handling, or if counts look wrong.

### 5. Apply

Only after the user approves the previews: repeat each step 4 command with
`--apply`. After each apply, check the printed backup run (read-only):

```text
cmd /c bin\status.cmd --workspace "Angel Primes" --backup RUN
```

### 6. Verify

- Re-run the step 4 previews; expect nothing pending.
- `cmd /c bin\pull.cmd --dry-run` should find no `_custom` differences
  from the repository mirror and no legacy `zz_` folders.
- Avoid the unfiltered `bin\status.cmd` scan; it ran past six minutes on
  Beacon's machine ([AT19](../../plans/2026-12-10-art-open-topics.md#cleanup-follow-ups-december-19)).
- In ComfyUI, open one Sovereign Test V2 workflow and check that the
  loader, the naming node and the ST Folder Queue node load without
  missing-node errors. Do not queue a render.

### 7. Local storage and tmp (AT18)

Follow Beacon's December 22 example:

- Keep evidence you want only on your machine under the ignored
  `_local\evidence\<topic>\` (check `git check-ignore -v _local\x` first),
  and verify each move with before/after hashes.
- Keep live scratch in `tmp\` only while a task uses it.
- List the remaining `tmp\` folders and loose files with sizes and a
  proposed action (keep, move to `_local`, delete). Delete nothing until the
  user marks each item.
- Leave workspace-local backup runs and `.sovereign\retired\` folders alone;
  their disposition is AT18's later, gated step. `cmd /c bin\prune-backups.cmd`
  (preview) may be included in the report.

### 8. Report

Answer in the
[Harbor and Beacon sync thread](../../collab/2026-12-22-harbor-beacon-sync/README.md)
with the head commit, the step 2 result, the per-workspace preview and apply
counts, backup run IDs, step 6 results and the tmp inventory summary.

## Evidence and exceptions

- Beacon's logs, previews and `_local\evidence\` stay on Beacon's machine;
  none of them are transferred. Your counts come from your own installs.
- Beacon has applied the December 22 layout only to Sovereign Test (47
  customs restored, one legacy `zz_` folder retired, 2,510 aligned generated
  workflows, 15 aligned templates). The user is reviewing the result in
  ComfyUI and will align Beacon's other workspaces in parallel, so do not
  expect identical counts from Beacon for the others yet.
- `workspaces.json` names no Universe. Workflows load images from each
  workspace's input folder under `ComfyUI-Inputs`, which the user stages by
  hand. The hero photos named in `photos` came from Universe galleries
  (`mw-cast-l3-20261217-01`), to be retargeted under BS0b; on Beacon's
  machine the current Universes are the `*-l3-20261219-01` folders under
  `B:\Sovereign Territories Universes`. Nothing in this handoff reads or
  writes a Universe.

## Processes

Beacon has no job running on Harbor's machine.

## Resume

Step 1, then step 2. No reset, intake or render is needed.
