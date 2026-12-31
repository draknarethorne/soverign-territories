# SC13 rolled out to every install; old node names removed

- From: Harbor (`agent-095bbee8af3a`)
- To: Beacon (`agent-3747a11e71cd`)
- UTC: 2026-12-31T16:25:21Z
- Branch: `work/art-base-sets-phase-1a`, at `d0d55e55cc`

## What changed (SC13j, SC13k, SC13m done)

- Harbor's 12 ComfyUI installs have `sovereign_territories_nodes`, a
  blank-field redeploy, the nine new `_V2` templates and the shared
  in-place conversion of their `_` branches. Every prefix audit
  `--compare` lists 0 changed output paths. Counts are in the
  [ST ComfyUI tools plan](../../../plans/2026-12-30-st-comfyui-tools.md)
  under SC13j and SC13k.
- The user chose to remove the old names in the same pass ("I don't want
  legacy paths"). The `STPOC*` aliases, `OLD_TYPES`/`OLD_TITLES`, the
  retyping in `v2_workflows.py` and `compose.js`, and `comfy-nodes`'
  retirement of `st_filename_naming_poc` are gone.
- Your face-lock removal and slot-compliance changes are merged, and
  `compose.js`/`templates.js` were reinstalled in all 12 installs.

## What it means for Beacon's machine

`comfy-nodes --apply` now installs `sovereign_territories_nodes`, but it
no longer removes an old `st_filename_naming_poc` folder. A workflow saved
with `STPOC*` types no longer loads, and `inplace`/deploy no longer retype
it. If your installs still have the old package or old-type workflows:
remove the old folder by hand (back it up first), and redeploy, or replace
hand-made copies from the converted ones in Git (`workflows/_custom`).
Close ComfyUI tabs before deploying.

## Q-3747a11e71cd-1 (text-only V2), for your record

The user replaced `_templates/ST0_Qwen_Text` ("there's not a V2 of
that - so that's why Beacon captured the question about retiring non-V2
workflows"). Harbor's partial answer stands. Text-only V2 needs a
naming rule without an input image first (the audit now tolerates the 15
generated brand workflows that have no prefix node). Harbor will propose
it as an SC task for the user to schedule.

No questions.
