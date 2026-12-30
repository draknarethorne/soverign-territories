# ST chain: design

**Status:** proposed (December 30, 2026). Not built. Based on the first
manual chain test (Drakness, December 29–30; evidence in the
[engine trials](../analysis/art-engines/2026-12-29-drakness-chain.md))
and the user's direction recorded in the
[art candidate templates plan](../plans/_archive/completed/2026-12-22-art-candidate-templates.md).
It builds on the [ST ComfyUI panels](st-comfyui-panels.md). Prompt and
engine choices per stage are in
[prompt and engine direction](art-prompt-engines.md).

## Goal

A card image is built by a **staged series of workflows**, each using the
engine that is strongest at that step, not by one engine doing everything.
A chain queues that series, so each stage takes the previous stage's chosen
outputs as inputs, and the user stops walking images up and down the stages
by hand. Every hero needs this, so a chain must be repeatable and mostly
automated.

The goal of the lower stages is that the image reaching a scene already has
the hero, outfit and pose right, so the scene only handles the background
and effects.

## Stages

| Stage | Job | Typical input |
| --- | --- | --- |
| `0_Edit` | Remove or replace the background of an original photo | Original photo |
| `1_Alpha` | Prime (dressed) and Bare figure, front or three-quarter (`3QG`, `3QR`) | `0_Edit` keeper |
| `2_Studies` | Hair changes | `1_Alpha` keeper |
| `3_Layers` | Pose and try-ons (motion, hair flying, a blowing kiss) | `1_Alpha`/`2_Studies` keeper |
| `4_Wardrobe` | Armour, gowns and outfits | Bare or Prime keeper |
| `5_Scenes` | A scene: setting, palette and outfit for the hero | Wardrobe keeper |
| Staged pass | Effects only, on an image that already has its scene | Scene keeper |

Open: whether pose (`3_Layers`) comes before or after wardrobe. A pose made
before the armour carries through; a pose made after can redraw the armour.
A chain run should compare both orders.

## Scene roles

Measured in the first chain test:

- **Ordinary scenes** (combat, glamour, minimal, with outfit, with
  companion) were built to start from an original, Bare or Prime image and
  create the whole scene, outfit included, at denoise about 0.8–0.9. Given
  an armour keeper they still re-describe the armour.
- **Hero scenes** carry the hero's palette (for Drakness: necromancer,
  Midnight Violet, amethyst). A scene from another hero (Fire Dragon is
  Draknora's) recolours the outfit to that hero's palette.
- **Staged scenes** (`data/art/_templates/heroes/5_Scenes/scene-staged-human.txt`)
  are a final pass that adds the scene and effects without redrawing. On a
  plain studio input they keep the studio; on a scene keeper they add
  effects and keep the setting, armour and pose. **Order: scene, then
  staged pass.**

## Keepers

A keeper is a generated image chosen for reuse as an input to a later
stage.

- **Location:** inside the workspace's input folder, under the person:
  `ComfyUI-Inputs\<workspace>\<Category>\<Person>\Keepers\<stage>\`. ComfyUI
  reads one input folder per install, so the loader, batch tabs and the
  `{category}`, `{character}` and `{name}` tags work unchanged.
- **Copied unchanged:** the generated filename (which names the engine and
  stage) and the PNG metadata (`prompt`, `workflow`) are kept, so the trace
  from keeper to original photo is never broken. An output not at the
  workspace's standard size (plain Qwen's 880x1184) is scaled and padded to
  it, keeping its name and metadata.
- **Keeping is explicit:** a run keeps its picks only when asked (a run
  option or checkbox); experiments leave no clutter. Un-kept outputs can
  still feed a later stage from the output folder (`name.png [output]`).
- Early keepers (`0_Edit`, `1_Alpha`) matter most: every later stage
  builds on them, and a good one can be reused for good.

## Starting points

A chain can start at **any stage** from existing keepers. With a solid
`1_Prime` or `2_Bare` keeper the user varies only later stages: hair in
`2_Studies`, a pose in `3_Layers`, an outfit in `4_Wardrobe`, then scenes.

## Pick modes

Each chain run chooses how a stage's outputs feed the next:

| Mode | Behaviour | Use |
| --- | --- | --- |
| Auto-pick | Score each output; the best one or more feed the next stage | Default once reliable |
| Run everything through | Every output feeds the next stage (2–3 runs per stage) | Unattended exploration |
| Hand-pick | Pause for the user to choose | Dedicated interactive time |

**Auto-pick is not reliable yet.** Face similarity to the traced source
photo (YuNet detection plus SFace embedding, using the most confident face)
rejects failures such as a wrong or distorted face. It cannot pick alone,
because an edit that barely changed the photo scores highest. Auto-pick
also needs:

- an "edit happened" check (background or outfit changed);
- missing-hands and leftover-clothing checks;
- a palette check for hero scenes.

## Stage selection

A chain runs only the workflows and engines known to suit each stage, like
pre-ticked checkboxes; interactively the user can tick others to test them.
Today's best known defaults are in the
[engine trials](../analysis/art-engines/README.md). Workflows known to be
weak can be **hidden from generation but kept**, so they can be brought back
(see [prompt and engine direction](art-prompt-engines.md)).

## ST Chain sidebar (vision)

- Preconfigured chains the heroes need (for example background, Prime,
  Raven, hero scene, staged effects).
- A custom chain builder: stages, workflows and engines per stage, runs per
  stage, pick mode and whether to keep.
- A keeper picker: choose existing keepers (hand- or auto-picked) as a
  chain's starting inputs, and save outputs as keepers.
- Progress per stage, using ST Jobs.

## Open decisions

1. The stage order (pose before or after wardrobe).
2. Auto-pick checks beyond face similarity, and their thresholds.
3. How a hand-pick pauses and resumes a chain inside ComfyUI.
4. Whether a person-folder batch skips `Keepers` unless chosen.
5. Where a chain definition lives (repository data, the install, or both)
   and its receipt (what ran, which picks, which keepers).

Work is tracked as SC1 (keepers) and SC2 (the chain) in the
[ST ComfyUI tools plan](../plans/2026-12-30-st-comfyui-tools.md).
