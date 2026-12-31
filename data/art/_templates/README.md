# Prompt templates

The text templates the prompt generator (`tools/generators/gen_prompt.py`) fills from the art data. Generated prompts go to `prompts/` and are never edited by hand.

## Layout

| Folder | What it is for | Used by |
| --- | --- | --- |
| `heroes/` | The hero pipeline: photo to Prime to Bare to studies, wardrobe, scenes and the finish. Only the heroes (angels, sisters, bound heroes) get this level of care. Split by the stage folders the art sets use, see below | `data/art/_sets/**`, `heroes/**` |
| `cards/` | `card-art.txt`: the direct template for the lower-tier cards (one step from a card's art data to an image, no Prime/Bare chain) | `data/art/cards/**` |
| `dragons/` | The Elder Dragons: pose, head and lair | dragon companions |
| `brand/` | Logos, title lock-up, key art, element icons | brand art |
| `_hero-template.txt` | The skeleton a new hero template starts from | by hand |
| `_archive/` | Retired templates no card uses, kept at their former relative paths (December 30: `edit-reference`, `prime-outfit-reference`, `celestial-experiment`). The generator tests skip it | nothing |

A template that serves every stage (a general one) belongs at the top of its kind's folder; a special-purpose one belongs in the stage or purpose folder that uses it. File names are unique across `heroes/` (the generator looks up its per-template defaults by file name).

## `heroes/` by stage

The folders carry the numbers of the stage folders in `data/art/_sets/<group>/<hero>/`, so a template sits next to the art that uses it.

| Folder | Templates | Art stage |
| --- | --- | --- |
| `1_Alpha/` | `pose-female-human`, `pose-male-human` (the Prime: photo to clean head-to-toe A-pose), `bare-human` (the Bare: set the build, bare skin; male heroes use it too, the generator turns its pronouns; a card with `"keyDetails": []` gets the preserve-the-source keep sentence instead of "the Critical details win", both worded in `_settings/phrases.json` `alphaBare`), `firered-prime-face-lock` (not a template: a paragraph put in front of the FireRed Prime prompt, see `docs/art/prime-flows.md`) | `1_Alpha` (Prime, Bare, Barefoot, Heels); also `3_Layers`, which re-uses the pose templates for the underlayers |
| `1_Alpha/experiments/` | `bare-base-human` (Bare Base: the bare figure straight from the photo), `bare-neutral-human` (Bare Neutral: a skin-tone base layer from the photo). Same labeled lines as the pose templates; the wearing comes from the `bare_base` / `base_layer` slots | `1_Alpha/2_Bare/base` and `1_Alpha/2_Bare/neutral`; both retain their original-photo input. Replacement/retirement is owned by the [art base sets plan](../../../docs/plans/_archive/completed/2026-12-10-art-base-sets.md) |
| `2_Studies/` | `hair-human`, `head-human` (close-up), `pose-view-human` (3/4, profile, back views), `motion-human` and its preservation variant | `2_Studies`, including `motions` |
| `4_Wardrobe/` | `wardrobe-human` (clothing and armor; armor cards fill the optional `Back:` and `Holding` lines), `showcase-human`, `showcase-photo-human` | `4_Wardrobe` |
| `5_Scenes/` | `scene-with-outfit`, `scene-with-companion`, `scene-glamour`, `scene-staged`, `scene-combat`, `scene-minimal` (all `-human`) | `5_Scenes` |
| `6_Finish/` | `polish-human` (light detail pass), `final-human` (the terminal look on a polished image) | `6_Finish` |

The first section of every template (above `prompt:`) says what image comes in and the denoise range; the denoise rule reads it from there.

The migration plan owns further revised Prime/Bare work and any eventual
retirement of first-shot variants after replacements pass. The first-shot
variants now live in `2_Bare`, and celestial edits in `4_Outfits/celestial`;
these moves do not change their prompts or input roles. Reconcile manual
labels, shared tokens and reusable data before revising those templates.

Wording rule for the positive prompt: say what the picture shows, not what it lacks. A negation there ("no straps", "without changing it") can put the named thing into the picture, and FireRed has no separate negative prompt at all. What to avoid goes in the negative prompt, or comes from a piece's `negatives`. Static text lives in the template; anything that may differ per hero is a `{{TAG}}` filled from the art data, even when every hero has the same value today.

## When you add a template

1. Put it in the stage folder of the art that uses it (or the next `heroes/` sub-folder for a new purpose, such as a prototype), with a unique file name.
2. Add its default Critical-details keys in `gen_prompt.py` (`TEMPLATE_KEY_DEFAULTS`) if it runs at a high denoise.
3. Point art cards at it by path, regenerate with `bin\prompts.cmd`, and check `git status prompts/`.
