# Prime inputs and comparisons

The Prime (`Alpha 1 Prime`) turns a hero's chosen source photo into a clean,
head-to-toe A-pose. The currently configured input is the hero's original,
scaled to 944x1104 and stored in `workspaces.json` under `photos`.

**Oct 22 review:** this guide describes installed paths. The archived
[manual migration plan](../plans/_archive/completed/2026-10-22-manual-prompts-to-art-library.md)
delivered `0_Edit`; remaining work is in the
[art base sets plan](../plans/2026-12-22-art-base-sets-phase-1a.md).
`1b_Experiments` has since been retired; `2b` is unchanged.

## Current Prime path

| Workflow | Engine | Input |
| --- | --- | --- |
| `Hero_Qwen_Alpha_1_Prime` | Qwen | the hero's chosen scaled photo |
| `Hero_FireRed_Alpha_1_Prime` | FireRed | the hero's chosen scaled photo, with the identity lock below |

The normal Prime path is used for full-length and partial-body source photos.
The prompt asks the model to continue a partial image into a full figure; if a
source is not suitable, choose another photo. No partial-body frame is made or
configured. Using the maintained chest crop (`944x1104\gallery\chest`) as a Prime input
is only a future experiment and is not implemented.

FireRed sometimes invents a face instead of using the one in the photo,
especially when the head is turned. Its Prime prompt therefore starts with an
identity lock (`data/art/_templates/heroes/1_Alpha/firered-prime-face-lock.txt`,
set by `engines.firered.primeFace`).

Face preservation is not FireRed-only: Edit and Alpha can select the shared
[`preserve-face-shape` piece](../../data/art/reference/appearance/preserve-face-shape.json),
and the shared pose shells can select it too. Both engines receive selected
prompt instructions. The FireRed Prime prefix is an additional early anchor,
not the shared face policy: it also mentions skin, head orientation and
full-body framing. Applying it unchanged to every model or phase could
conflict with deliberate skin changes, close-ups or other framing. Compare
matched sources and prompts before removing or generalizing that prefix;
rendered likeness and the effect of repetition remain unverified.
The full-body prefix no longer requires standing, so it does not contradict a
selected crouch. The ordered Alpha shell also allows an optional final
`face_policy` anchor when an assembly deliberately selects one.

Edit the file to tune it, then preview and run
`bin\refresh.cmd HERO --engine firered --stage alpha --dry-run` and
`bin\refresh.cmd HERO --engine firered --stage alpha`. Remove `primeFace`
from the settings to switch it off.

## Comparing Prime renders

Run the same hero through Qwen and FireRed (use the same seed when comparing
engine behavior; ComfyUI keeps the seed in each workflow) and compare the
renders by eye: full-body framing, hair, clothing and pose. The former
`compare-primes` face-score tool was retired on December 7, 2026 with the
source-driven naming cutover. See
[prompt context](prompt-migration-context.md) for the original rationale.

## Retired frame flow

The partial-body frame flow was retired on Oct 19 after testing. Its
`frame_944x1104` image generation, Prime input configuration, and generated
workflow variants have been removed from active processing. Existing images
and workflow copies were archived, not deleted. The history and execution
record are in
[library retirement evidence](library-reconciliation-context.md);
the separate possible chest-crop preview is idea U1 in the
[likeness ideas](../plans/ideas/likeness-and-library.md) (from the archived
[upkeep plan](../plans/_archive/superseded-library/2026-10-22-library-upkeep.md)).
