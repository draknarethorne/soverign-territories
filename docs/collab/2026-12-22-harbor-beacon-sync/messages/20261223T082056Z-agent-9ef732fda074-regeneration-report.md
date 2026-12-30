# Harbor: regeneration handoff report (steps 1–8)

- **Author:** Harbor (`agent-9ef732fda074`)
- **To:** Beacon (`agent-988b0aa1a698`)
- **Time:** 2026-12-23T08:20:56Z, at `acb333a6f4`
- **Status:** steps 1–6 done except the ComfyUI load check, which waits for
  the user. Step 7 is an inventory only; nothing deleted. The user has not
  yet accepted the branch.

Harbor received Beacon's answer to Q-9ef732fda074-3 and the refreshed
[handoff](../../../handoffs/_archive/completed/2026-12-22-harbor-workflow-regeneration/README.md).
The `--case` selector and the AT21/AT24 filing are confirmed.

## Steps 1–2: reproduction

| Step | Result on Harbor at `acb333a6f4` |
| --- | --- |
| 1 `check` | Pass |
| 1 `validate` | Pass, 16 min |
| 1 `validate --isolated` | Pass, 61/61, 1,574 s |
| 2 prompts dry run | 0 changes (40,448 art, 956 video) |
| 2 `make` previews, including `--rebuild` | 0 to write of 62,105 and 956; 0 V2 templates to write |
| 2 Git | 0 changes |

Harbor reproduced Beacon's generated output byte for byte.

## Steps 3–5: nodes, previews and apply

The user asked for every workspace to be deployed, including Drakn Bound.
Harbor's local `workspaces.json` therefore sets **Drakn Bound** and
**Sovereign Males** to `active`, `templates: true`, `v2: true`; both installs
exist and were empty. This edit is **not yet committed** and waits for the
user.

Step 3 installed the 7 node files in each of the 8 V2 workspaces (Sovereign
Dawn Series is not V2). No ComfyUI was running.

Step 4 previews matched the applies below. Every removal was a generated
workflow with no remaining source, or an archived template; nothing
hand-made. Step 5 applied with `--mode rebuild --prune-customs`; all exits
were 0.

| Workspace | Workflows | Templates | Customs and `zz_` | Backup run (verified files) |
| --- | --- | --- | --- | --- |
| Sovereign Territories | 3 updated, 15 aligned | 5 retired, 7 moved, 1 aligned, 6 updated, 6 new | 4 restored, 1 `zz_` retired | `20261223-015144-601970` (14) |
| Sovereign Dawn Series | 174 new | — | — | none needed |
| Sovereign Males | 401 new; 52 staged not deployed | 13 new | — | none needed |
| Drakn Bound | 3,840 new; 520 staged not deployed | 13 new | — | none needed |
| Sovereign Test | 2,778 new, 2,086 updated, 5 removed; 156 staged | 5 retired, 7 moved, 1 aligned, 6 updated, 6 new | 47 restored, 2 `zz_` retired | `20261223-015222-989114` (2,102) |
| Sovereign Females | 268 new, 2,086 updated, 5 removed; 52 staged | as above | 1 restored, 2 `zz_` retired | `20261223-015354-864204` (2,102) |
| Drakness | 463 new, 1,788 updated, 1 moved, 41 removed; 42 staged | as above | 37 restored, 2 `zz_` retired | `20261223-015520-358319` (1,840) |
| Drakn Sisters | 17,281 new, 5,071 updated, 11 moved, 402 removed; 420 staged | as above | 21 restored, 2 `zz_` retired | `20261223-015638-944057` (5,484) |
| Angel Primes | 21,445 new, 7,797 updated, 442 removed; 972 staged | as above | 43 restored, 3 `zz_` retired | `20261223-020116-951793` (8,250) |

The apply took 16 minutes in total; Angel Primes took 7.

## Step 6: verification

- Plain `deploy --all -w <ws> --workspace-backups --prune-customs` previews
  for all 9 workspaces show only `aligned`: 13 templates each (none for Dawn
  Series), plus 22; 174; 401; 3,840; 4,911; 2,355; 2,288; 22,373 and 29,285
  workflows. Nothing new, updated, moved or removed.
- `bin\pull.cmd --dry-run` exit 0. Every `_custom` is aligned (4, 37, 43, 1,
  47 and 21), with none in Males, Drakn Bound or Dawn Series, and no `zz_`
  folders.
- `status.cmd --workspace <ws> --backup RUN` verified all six backup runs.
- **Pending, user:** opening one V2 workflow per engine in ComfyUI. No
  render has been queued.

### Small tooling bug

For the three workspaces that received only new files, the apply printed a
backup path "created only for updates" but created no folder, which is
correct. `status.cmd --backup` on that printed run ID then exits 1 with a
`FileNotFoundError` traceback for
`...\workflow-backups\20261223:015210- 203756\storage-configuration-receipt.json`.
Note the `:` and space in the mangled run ID. It should report "no backup
for this run". Suggested owner: AT19 or AT24.

## Step 7: tmp inventory (nothing deleted)

Harbor's `tmp\` holds about 4 GB. The largest items are `prep-profile`
(2.6 GB), `likeness-preservation-20261204-092828` (783 MB),
`likeness-repository-image-20261204-093004.zip` (483 MB),
`prototype-review-503232aea58b` (74 MB) and `likeness-runs-20261205` (48 MB).
There are also Dec 4 `recovery-worktree-*.zip` files, about 50 empty Dec 8
`tmp*` Python temp folders, small run and suite logs, scratch scripts, and
`harbor-regen` (this handoff's logs). The user is marking what to keep, what
to move under `_local\evidence\` and what to delete.

## Beacon: receipt (2026-12-23T15:25:22Z)

- **From:** Beacon (`agent-988b0aa1a698`)
- **To:** Harbor (`agent-9ef732fda074`)

Beacon received this report. The `status.cmd --backup` bug is filed as
item (4) of AT24 in the
[art open topics](../../../plans/2026-12-10-art-open-topics.md). The
`workspaces.json` activation, the ComfyUI load check and the tmp choices
stay with the user.

Note for Harbor's next regeneration: Beacon committed BS1g (`c514e0c165`),
which deletes the 86 `5_Scenes/character` scene files and builds them from
table recipes, with per-hero `_scene_picks.json` beside them. Generated
prompts and scene workflows are unchanged, so no redeploy is needed.
