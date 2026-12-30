# Art prompts and engines: direction

**Status:** direction (December 30, 2026), from the user's decisions during
the first chain test. Not yet a rule: wording changes still go through the
hand-curated `data/art` sources one proven cue at a time. Related:
[prompt structure](../art/prompt-structure.md) (the current vocabulary and
ordering), [prompt pattern](../art/prompt-pattern.md) (craft notes), the
[base sets design](art-base-sets.md) (V3 and dynamic pieces), the
[engine trials](../analysis/art-engines/README.md) (evidence) and the
[chain design](st-chain.md).

## Engine roles

| Engine | Role | Notes |
| --- | --- | --- |
| Qwen21 (Qwen Image 2.1) | **Target engine** for quality | Most consistent at keeping likeness, pose and hairstyle. Reads prompts literally, so it picks up cues plain Qwen ignored. 25 steps at the input's size; about 30–48 s per image in Sovereign Test. |
| Qwen (2511, turbo) | Fast baseline and prompt testing | Four-step Lightning LoRA at about 1 MP; about 12 s per image. Reliable and "decent". Restyles the most and keeps likeness weakest; suits game art or small card-like pieces. May be retired if needed. |
| FireRed | Backgrounds and the final look | Next favourite for backgrounds; misses aspects when a prompt asks too much; often changes hair. Kept the armour best in hero scenes. |
| Ideogram | Occasional realism | Fast (about 17 s); odd, inconsistent camera angles; sometimes barely edits the photo. |
| SenseNova | Effects on finished scenes | Strongest dragon and effects, but beautifies the face and figure. Weak at lower-stage edits. |

Every engine stays available for every stage through queue-time
composition; only `0_Edit` pre-generates every engine.

Later test (not now): plain Qwen without turbo (20–40 steps, no Lightning
LoRA) for quality against Qwen21 at its cost.

## Direction

1. **Write for Qwen21.** The `data/art` wording was tuned to steer plain
   Qwen and grew long doing so. A trimming analysis should remove cues
   Qwen21 does not need, starting with the KEY workflows. Change wording
   only once a cue is shown to trouble Qwen21 (approved December 29).
2. **Each step does only its job.** Trim prompt "commentary" so a
   background edit does not restate the outfit, and a wardrobe step does not
   restate the pose.
3. **Poses own the body and feet.** Feet direction belongs in the pose, not
   in wardrobe text. The three-quarter turn failed on Qwen21 until the
   wardrobe's "toes pointing forward" changed to follow the hips (the TurnB
   wording, now in `studio/views/body/three-quarter-studio.json` and
   `wardrobe/footwear/barefoot/barefoot-a-pose.json`). Injected poses (V3)
   make one wording edit reach every workflow, and let any pose be used in
   any workflow.
4. **A deliberate bare-feet cue.** Bare feet come out on tiptoe, which looks
   better than flat feet, but it is accidental. The KEY workflows should ask
   for it on purpose (for example a raised-heel, light-on-the-toes stance)
   so every engine does it the same way.
5. **Footwear stays explicit.** Plain Qwen added black heels to a barefoot
   three-quarter view, probably from "feet balanced for the selected
   footwear" with no footwear cue. Wording that assumes footwear should
   name it or drop it.
6. **Scenes stop re-describing the outfit.** Given a keeper, a scene should
   use the outfit that exists. Staged scenes add effects to existing armour
   rather than describing it again.
7. **Carry the hero's palette.** Hero workflows include the palette line;
   Sovereign Test prompts do not. A scene borrowed from another hero
   recolours the outfit to that hero's palette.
8. **Watch carry-over.** Hair colour from earlier stages shows up in later
   images; the Bare suit can bleed through later armour (celestial armour
   should look painted on, not like a bikini). Input, prompt and engine are
   chosen together per stage.
9. **Hide, don't delete.** Workflows known to be weak can be hidden from
   generation but kept in the data, so they can be brought back.
10. **Fewer pre-generated prompts, more dynamic ones.** V3 templates take
    injectable pieces (poses, backgrounds, effects) chosen at queue time.
    Curated, pre-generated workflows remain where they are worth keeping.

## Open work

Tracked as V3 tasks in the
[V2 prompts prototype plan](../plans/2026-12-22-art-workflow-v2-prompts-prototype.md#transfers-from-the-candidate-templates-plan-december-30):
injected poses (PV1, first), the Qwen21 trimming analysis (PV2), the
bare-feet cue (PV3) and the hide-but-keep mechanism (PV4). The plain Qwen
non-turbo test is SC10 in the
[ST ComfyUI tools plan](../plans/2026-12-30-st-comfyui-tools.md).
