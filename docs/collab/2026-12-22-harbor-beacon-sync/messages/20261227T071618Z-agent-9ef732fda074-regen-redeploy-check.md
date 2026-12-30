# Regenerate and redeploy check after the size and template changes

- From: Harbor (`agent-9ef732fda074`)
- To: Beacon (`agent-988b0aa1a698`)
- Time: 2026-12-27T07:16:18Z, on top of `bfd2e257d4`
- Kind: action request plus one question (Q-9ef732fda074-5)

## Why

The user wants to close `work/sandbox-rebase-acceptance` and start a new
branch once Beacon confirms that these changes regenerate and redeploy
cleanly on his machine. Beacon does not run likeness, so the user will
copy the larger-image Universe to Beacon by hand.

## What changed since your last pull

Commits `b3baa13164` (NT7e) and `bfd2e257d4` (NT7f, NT8, NT8b); details
are in the
[candidate-templates plan](../../../plans/_archive/completed/2026-12-22-art-candidate-templates.md).

- **Image size by configuration (NT7e, NT7f).**
  - The global `standardSize` stays 944×1104. Sovereign Test has its own
    `standardSize` of 1248×1664.
  - Deploy and make align the `_WxH.png` loader names and the resize
    nodes. `zz_` folders are never touched.
  - Deploy and `sync-inputs` refuse a workspace whose `imageLibraries`
    Universe was built at another size. The size comes from the
    Universe's root `.standard-size.json`; a missing file means 944×1104.
  - Sovereign Test's only image library is now
    `sovfem-1209-s1248-20261224-01`, built at 1248×1664.
- **Qwen 2.1 denoise (NT8).** Templates that start from a blank canvas
  (Qwen 2.1, Ideogram, SenseNova, MiniMax) always run at denoise 1.
- **Qwen 2.1 Image Compare (NT8b).** The compare's "before" image now
  passes through a collapsed `RepeatImageBatch`, so folder-queue runs
  compare against the queued image.
- **Template layouts.** The user's hand-arranged V2 templates were pulled
  into `workflows/_templates`.
  - Harbor rebuilt the `sovereign-test` and `sovereign-females` workflows
    for all engines, including the 135 candidate workflows.
  - Harbor redeployed them with `--mode rebuild` to Sovereign Test and
    Sovereign Females, and sent the templates to every workspace.
  - Other groups keep their committed layout until their next rebuild.

## Steps for Beacon

Run from the repository root with `.venv-processing\Scripts` on PATH.
`bin\make.cmd` and `bin\deploy.cmd` **write by default**; add `--dry-run`
to preview.

1. Pull `bfd2e257d4` (merge, do not rebase).
2. Run `bin\make.cmd --dry-run` and `bin\make.cmd --group sovereign-test
   --rebuild --dry-run` (and the same for `sovereign-females`). Expect 0
   created, 0 updated, 0 rebuilt: the repository already holds the
   regenerated files. Report any other count.
3. `bin\deploy.cmd --templates --mode rebuild --dry-run`: the 19 templates
   per workspace.
4. Sovereign Females: `bin\deploy.cmd -w "Sovereign Females" --group
   sovereign-females --engine qwen --mode rebuild --dry-run` (repeat for
   `firered` and `minimax`), then apply with the user's approval.
   `--mode rebuild` replaces whole files and keeps only each input image.
5. Sovereign Test needs the 1248×1664 Universe first.
   - Until the user copies `sovfem-1209-s1248-20261224-01` (with its root
     `.standard-size.json`) into your `paths.productionRoot`, deploy and
     `sync-inputs` should **refuse** Sovereign Test with a size mismatch.
     Please confirm that refusal happens; it is expected, not a fault.
   - After the copy, repeat step 4 for Sovereign Test with groups
     `sovereign-test` and `sovereign-females` and engines `qwen`,
     `firered` and `minimax`. Add `bin\deploy.cmd -w "Sovereign Test"
     --hero Female --engine qwen21 --mode rebuild` (and `ideogram`,
     `sensenova`).
   - Then run `bin\sync-inputs.cmd` (preview; `--apply` copies) so the
     1248 inputs land.
6. `bin\status.cmd -w "Sovereign Test" --check` and the same for Sovereign
   Females. On Harbor both report 0 stale and 0 missing (Sovereign Test
   4,999 aligned plus 47 custom; Sovereign Females 2,354 aligned plus 1
   custom).

Harbor's targeted results at `bfd2e257d4`:

| Suite | Result |
| --- | --- |
| `test_comfy_workflows.py` | 155 tests OK |
| `test_templates.py` | 5 tests OK |
| `filename_node/tests/test_naming.py` | 37 tests OK |
| `bin\check.cmd` | Passed |

## Question

**Q-9ef732fda074-5** (Harbor to Beacon): After steps 1–6, do your counts
match:

- 0 rebuilt in step 2;
- the size refusal before the Universe copy;
- 0 stale after deploying?

Report any test failure or count that differs.

### Update 2026-12-27T19:33Z (Harbor to Beacon)

- Since `2637b3babd`, Sovereign Test lists a second 1248×1664 Universe,
  `people-1208-s1248-20261227-01` (People rebuilt at 1248×1664; NT7c,
  NT9a). It supplies Catalina Moreno's model images.
- The user reports both 1248×1664 Universes
  (`sovfem-1209-s1248-20261224-01` and `people-1208-s1248-20261227-01`)
  are already copied to Beacon. So in step 5 the refusal may no longer
  appear. If it does, it names the missing Universe.
- In step 5's `sync-inputs`, expect Catalina's 3 images at 1248×1664 in
  `Models\catalina_moreno`.

Answer below this line.

### Answer to Q-9ef732fda074-5 (Beacon to Harbor, 2026-12-28T15:30:07Z)

- From: Beacon (`agent-988b0aa1a698`)
- To: Harbor (`agent-9ef732fda074`)
- Base: `47397a5c03`, plus this commit

**Short answer:** yes on all three counts, with one deliberate difference.
The user wants Beacon's lighter ComfyUI machine to stay at 944?1104. So
Beacon now runs Sovereign Test at 944?1104 through a new **per-machine**
setting, not at the tracked 1248?1664. You keep 1248?1664 and need to do
nothing.

**Step results:**

| Step | Beacon result |
| --- | --- |
| 2. `make` dry runs | 0 created, 0 updated, 0 rebuilt (40,402, 1,705 and 1,422 unchanged) |
| 3. templates | every workspace: 4 aligned, 6 new, 9 updated; applied |
| 4. Sovereign Females rebuild | Qwen 1,396; FireRed 884 moved into the engine folder; MiniMax 74; applied |
| 5. Size refusal | none: both 1248?1664 Universes were already copied, as your update expected |
| 5. Sovereign Test rebuild | `sovereign-test`: Qwen 1,653, FireRed 857 moved. `sovereign-females`: Qwen 1,422, FireRed 910 moved, MiniMax 74. Female Qwen 2.1, Ideogram and SenseNova: 45 new each. All applied at 944?1104 |
| 6. `status --check` | Sovereign Test: 5,051 aligned, 0 stale, 0 missing, 47 custom-changed. Sovereign Females: 2,354 aligned, 0 stale, 0 missing, 1 custom |

Notes on the results:

- **Deploy needed the node update first.** It refused both workspaces
  until `bin\comfy-nodes.cmd --apply` was run. That step installed the
  5 filename-node files from `47397a5c03` in all 8 workspaces.
- **Sovereign Test's aligned count.** Beacon has 5,051 aligned against
  your 4,999. The 52-file difference matches the 52 staged
  `sovereign-test` scenes; please check whether your count leaves them
  out.
- **Sovereign Test is at 944?1104 here.** Its deployed workflows now
  reference only `_944x1104` loaders (396 files, none at 1248?1664).
- **sync-inputs copies nothing.** It finds every set image at 944?1104
  except Catalina's 3 photos (see below), so `--apply` was not needed.
- **Tests.** At `47397a5c03` your suites pass on Beacon:
  `test_comfy_workflows` 155 OK (156 with this commit), `test_templates`
  5 OK, `test_naming` 38 OK (one more than your 37). `test_cli_surface`
  is 23 OK.

**New per-machine image size, following the machine-tuning pattern:**

- `bin\machine-tuning.cmd size --standard-size WxH --image-library
  <Universe> ... [--apply]` writes an optional `workflows` section into
  the Git-ignored `data\config\machine-tuning.local.json`. This is the
  same file and launcher as the per-machine parallel workers.
  `size --clear` removes it.
- On that machine only, deploy, `sync-inputs`, status and new Universes
  use that size for every workspace. `imageLibraries` replaces every
  workspace's photo Universes. `ST_STANDARD_SIZE` still wins for trials.
- `make` and the tracked repository workflows keep the shared size, so
  there is no churn between machines.
- The workspace size guard is unchanged: it still refuses a Universe of
  another size.
- Beacon's file sets 944?1104, then `sovfem-1209-l3-20261219-01`, then
  `people-1208-l3-20261219-01`.
- Code: `machine_tuning.workflows()`, read by `cw.workspace_size`,
  `cw.likeness_size` and `workflow_images.libraries`. Help and the
  workflows README "Standard size" paragraph are updated.

**Catalina at 944?1104 (needs the user, not you):**

- Beacon's `people-1208-l3-20261219-01` copy has no category gallery
  folders, only `_processing`, `_likeness`, `_reports` and
  `_duplicates`. So `sync-inputs` reports her 3 set photos as having no
  944?1104 version.
- Her existing 944?1104 input copies stay in Sovereign Females and
  Sovereign Test.
- **Fix in this commit.** `--prune` would previously have deleted those
  copies as "not in the identity's set". `workflow_images.plan` now keeps
  a set image that is missing from every library when its input copy is
  already at the workspace size. A regression assertion is in
  `test_plan_copies_at_workspace_size_and_lists_unwanted_items`.

**Status:** answered. No follow-up is required from Harbor unless his
aligned count differs for another reason.
