# Harbor: sync active ComfyUI workspaces and clean up (December 20)

| Field | Value |
| --- | --- |
| Sender | Beacon (workflow stream) |
| Recipient | Harbor, on Harbor's machine |
| Created | 2026-12-20 |
| Branch | `work/sandbox-rebase-acceptance`, published with this handoff |
| Status | Published; recipient acknowledgment pending |

This is a communication handoff. It does not move likeness work or change
Harbor's Queue focus. It is also a test of whether the runbook and launchers
are enough on their own, so report any step that does not behave as written.

**Superseded for execution on December 22.** The repo's workflow/custom
layout and V2 templates have changed since this handoff. The user reports
Harbor's rebase-acceptance goals are met and his documentation cleanup is in
progress, but this workspace-sync handoff has no independent execution
confirmation. Do not use its old counts or steps for the next sync; use the
[December 22 regeneration handoff](../../completed/2026-12-22-harbor-workflow-regeneration/README.md)
instead.

## Work

Bring Harbor's active ComfyUI workspaces to the repository's December 19
state, which Beacon has already deployed on its own machine:

- the wardrobe body-showcase pass (`99a92be4c9`);
- the BS5a set migrations.

Then inventory old workflow backups and scratch for cleanup.

The generated prompts and workflows are tracked in git, so no regeneration
is needed. Pull, then deploy.

**Expected result.** Beacon's final dry runs on December 19 reported these
workflows aligned, with nothing pending:

| Workspace | Aligned |
| --- | --- |
| Drakn Sisters | 22,352 |
| Drakness | 2,251 |
| Angel Primes | 29,242 |
| Sovereign Females | 2,354 |
| Sovereign Test (Sarazin) | 2,131 |

Your counts can differ only where your installs hold different custom
`zz_` files.

## Authority

- **Allowed, user-requested:**
  - `git pull`.
  - Deploy dry runs.
  - Deploy applies to these five active workspaces, after the user has
    seen the dry-run summary.
  - Read-only inventories.
- **User-only:**
  - Deleting any backup run, the Production `_backup` stamps or `tmp`
    content.
  - Changing input photos.
- **Never:**
  - Renders or Production photo-library changes.
  - An unfiltered `sovereign-test` deploy (it includes Nizaras); target
    Sarazin as shown below.
  - Deploying planned workspaces (Sovereign Males, Drakn Bound, Elder
    Dragons); the tool skips them anyway.
  - Overlapping these steps with a heavy likeness run on the same disk.

## Commands

Run each command attached, in the repository root. A lost shell kills a
deploy. The large groups take about an hour each to apply.

### 1. Sync and confirm roots

```text
git pull --ff-only
```

Defaults come from `workflows/workspaces.json`:

- `installsRoot`: `B:/Comfy-Desktop/ComfyUI-Installs`
- `inputsRoot`: `B:/Comfy-Desktop/ComfyUI-Inputs`
- Production root: `B:/Sovereign Territories`

If your machine differs, set `SOVEREIGN_TERRITORIES_INSTALLS_ROOT`,
`SOVEREIGN_TERRITORIES_INPUTS_ROOT` and
`SOVEREIGN_TERRITORIES_PRODUCTION_ROOT` for the session. See the
[original photos runbook](../../../../art/original-photos.md) for the full list.

### 2. Preview each workspace

The `python` form previews by default.

```text
python tools\workflows\comfy_workflows.py deploy --group drakn-sisters --engine both --workspace-backups
python tools\workflows\comfy_workflows.py deploy --group angel-primes --engine both --workspace-backups
python tools\workflows\comfy_workflows.py deploy --group sovereign-females --engine both --workspace-backups
python tools\workflows\comfy_workflows.py deploy --group sovereign-test --hero Sarazin --engine both --workspace-backups
```

The `drakn-sisters` group deploys to both Drakn Sisters and Drakness. Staged
scenes stay excluded by default; leave them excluded.

We recommend `--workspace-backups`. Replaced workflows are then backed up
inside each install under `.sovereign\workflow-backups\<run>\`, with
receipts, instead of the Production root, which is being sunset. Without
it, backups go to `<Production root>\_backup\<stamp>\`, which is where
Beacon's December 19 run wrote about 17,000 files (about 699 MB).

Report the new, updated, moved and removed counts per workspace to the
user. Deploy keeps the Load Image value of existing workflows, so the
user's manual input choices survive.

### 3. Apply

Apply only after the user approves the previews. Repeat the same four
commands with `--apply` added. After each apply, verify the backup run it
printed (this check is read-only):

```text
cmd /c bin\status.cmd --workspace "Angel Primes" --backup RUN
```

### 4. Verify

Re-run the step 2 previews and expect zero pending changes. Avoid the
unfiltered `bin\status.cmd` scan: on Beacon's machine it ran for more than
six minutes and was stopped.

### 5. Inputs (report only)

```text
cmd /c bin\sync-inputs.cmd
```

This previews images that the workflows load but a workspace's input folder
lacks. The 15 hero photos that changed on December 19 (`photos` in
`workspaces.json`) came from the `mw-cast-l3-20261217-01` Universe gallery
(`<side>\<hero>\944x1104\gallery\full\`). They will be retargeted under BS0b
against the new baseline gallery in `sovfem-1209-l3-20261219-01`, and the
user is realigning
inputs by hand. Report what is missing; do not copy anything without the
user.

### 6. Cleanup inventory (AT18)

Do not delete anything until the user has approved each class.

1. **Workspace-local backup runs.** Preview:

   ```text
   cmd /c bin\prune-backups.cmd
   ```

   This keeps 7 days and each workspace's newest run. Add `--apply` only
   with the user's approval.
2. **Production-root workflow backups.** List the
   `<Production root>\_backup\<stamp>\` runs with their sizes. No launcher
   prunes these. Do not touch other storage roots, and do not touch
   non-workflow backups such as `library-*` runs. Report to the user.
3. **`tmp\` scratch.** Inventory it by folder and size. Keep legacy feedback
   notes, receipts, and anything a likeness run, plan or handoff
   references. Report candidates only.

Record the outcome in
[open topic AT18](../../../../plans/2026-12-10-art-open-topics.md). The
[workflow runbook](../../../../../workflows/README.md) is the command reference.

## Evidence and exceptions

- Beacon's December 19 logs are local to Beacon's machine; do not expect
  them on yours.
- If a dry run on your machine shows removals of hand-made `zz_` files, or
  counts far from the table above, stop and report. Deploy never removes
  custom `zz_` workflows, so that would be a defect.

## Processes

Beacon has no job running on Harbor's machine.

## Resume

Step 1, then the step 2 previews. No reset or intake is needed.
