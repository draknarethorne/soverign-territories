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
[candidate-templates plan](../../../plans/2026-12-22-art-candidate-templates.md).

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
