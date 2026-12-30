# Drakness chain test (December 29–30, 2026)

The first manual run of the [chain design](../../design/st-chain.md) on
Harbor, in the Sovereign Test workspace, using Drakness's original photos
(category `Sisters`). It ran one stage at a time with ST Batch
(`bin\batch-queue.cmd --yes`). Keepers were copied unchanged into
`ComfyUI-Inputs\Sovereign Test\Sisters\Drakness\Keepers\<stage>\`. The
method is in the [engine trials README](README.md). This was an
exploratory run, to be repeated in full once the chain is automated.

## Stage 1: `0_Edit` background (10 workflows × 2 photos)

Background and Background Plus on Qwen, Qwen21, FireRed, Ideogram and
SenseNova.

- Qwen21 gave the cleanest background removal while keeping the person.
  Its Background Plus renders of both photos were kept (`Keepers\`).
- Ideogram barely changed the photo, so it scored highest on face
  similarity. That is why the face score alone cannot pick a keeper.
- FireRed changed hair; SenseNova did poorly at this lower-stage edit.
- Face scores ranged from 0.50 to 1.00 across the stage.

## Stage 2: `1_Alpha` (48 jobs)

Prime and Bare Figure, front and `3QG`, on Qwen, Qwen21 and FireRed, from
the two stage-1 keepers.

- Qwen21 was the most consistent across runs and kept the selfie's bun.
- Plain Qwen let the bun down (face 0.60–0.68), but was the only engine
  whose `3QG` actually turned the body.
- No hands went missing. The face score mostly agreed with the visual
  picks.
- Kept: Qwen21 Prime, Qwen21 Bare, and plain Qwen Bare `3QG` (padded from
  880x1184 to 1248x1664), all from the garden photo (`Keepers\1_Alpha\`).

### Three-quarter wording (6 jobs, scratch copies, Qwen21)

| Variant | Change | Result |
| --- | --- | --- |
| TurnA | Firmer turn sentence (whole body rotated about 45 degrees, head back toward the camera) | Partial turn |
| TurnB | TurnA plus "toes angled the same way as her turned hips" instead of "toes pointing forward" | Clear three-quarter turn in all 3 runs, likeness kept |

Two cues held Qwen21 front-on: the weak view sentence and the outfit's
forward-facing feet. TurnB went into `data/art` (user-approved) and was
regenerated for Sovereign Test only.

Verification batch `a480a21be804` (Prime front and `3QG`, Qwen and Qwen21,
2 runs each):

- Qwen21 `3QG` turned clearly in both runs, barefoot.
- The front Primes were unchanged on both engines.
- Plain Qwen `3QG` turned but added black heels in both runs.

## Stage 3: `4_Wardrobe` Raven

`Drakness_Qwen_Armor_Raven` and the curated Raven Stance workflow, on the
three `1_Alpha` keepers.

- Raven (Qwen) dressed the keeper well and kept her pose.
- Stance redraws its own fixed pose regardless of the input.
- Two Raven renders were kept (`Keepers\4_Wardrobe\`).
- Qwen21 keepers were named `Unknown_...` here: the trace did not
  recognise Qwen21 names, which have no trailing `_`. This was fixed in
  `naming.py`, with a test.

## Stage 4: scenes on the Raven keepers

### Batch `6c026e9f5725` (20 jobs)

- Fire Dragon (Draknora's scene) on Qwen, Qwen21 and FireRed turned her
  outfit red and gold. Qwen21 restyled the armour the most. Best face
  score: 0.77.
- Signature (Qwen, Drakness's scene) gave a purple necromancer graveyard
  and kept the Raven armour (0.73). Kept (`Keepers\5_Scenes\`).
- Staged_Eclipse (Qwen) on the studio keeper kept the outfit and pose but
  stayed in the grey studio, adding only amethyst mist (0.52–0.66). The
  template's opening "preserve ... exactly" wins over its `Environment:`
  line.

### Batch `8442d59d23e6` (18 jobs)

Drakness's hero scenes (Elegant, Elegant_2 and Translucent from
`_originals/9_Heroes`) on Qwen, Qwen21 and FireRed. Every engine gave
purple necromancer staffs, smoke and amethyst glow: her palette line
carries the colours.

| Engine | Armour kept | Setting | Face |
| --- | --- | --- | --- |
| FireRed | Most faithfully | Good, but one Elegant_2 render stayed in the studio | Up to 0.77 |
| Qwen21 | Yes | Dark arches and smoke | 0.66–0.74 |
| Qwen | Restyled (gowns, swirl backdrops) | Stylised | 0.63–0.69 |

Kept: Qwen21 Translucent (`Keepers\5_Scenes\`).

## Stage 5: staged pass on a scene

Batch `4fa675ece579`: Staged_Eclipse on the kept Signature scene. It kept
the graveyard, armour and pose and added the eclipse sun and mist. A staged
scene works as an effects pass once a scene exists, which confirms the
order: scene, then staged pass.

## Earlier comparison: Fire Dragon on five engines

Before the chain (December 29, two reference photos each; visual
judgements, not scores):

- Qwen21 kept likeness best.
- SenseNova had the strongest dragon and effects but beautified the face.
- Qwen21, FireRed and Ideogram let the reference outfit, scenery or padding
  leak through.
- Plain Qwen gave the best illustrated look but the weakest likeness.

## Conclusions

- Qwen21 is the most consistent at keeping the person through the lower
  stages, and is the target engine.
- The face score is a failure filter, not a picker.
- Scenes need the hero's own palette. Staged scenes need a scene keeper as
  input.
- Wording tuned for plain Qwen can hold Qwen21 back. Feet and turn cues
  belong in the pose.
- Open: pose before or after wardrobe; the bare-feet cue; a SenseNova or
  Ideogram effects pass after a scene.
