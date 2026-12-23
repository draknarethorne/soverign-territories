# Tutorial: creating video JSON (by hand or with AI)

How to turn a finished image into a short animated clip (a reel or teaser) with the same data-driven approach as the art. It
assumes you have read [tutorial-art.md](tutorial-art.md) or at least know that prompts are generated from small JSON files.

> The pipeline is built and the example workflows deploy cleanly, but the first renders are still to come. Treat the settings
> below as a starting point and expect to tune them.

## The model in one minute

```text
finished image (art card or any picture) + a list of actions --(animation card)--> video prompt .txt --> MiniMax workflow --> clip
                                                                 gen_animation.py                      comfy_workflows.py
```

You write a card that lists what should happen, in order. The generator turns each action into its own timed block, joins them
with transitions, adds a short summary of the image so the model knows what it is looking at, and writes a prompt. The workflow
tool puts that prompt (and the length) into one of the two `ST6_MiniMax_*` templates, chosen by the card's `format`.

| File | Where | What it is |
| --- | --- | --- |
| Card | `data/animation/_sets/<group>/<slug>/7_Video/<family>/<slug>-video-<name>.json` | One animation: source, look, actions |
| Motion | `data/animation/motions/<family>/*.json` | A reusable action (blow a kiss, eyes glow) |
| Sequence | `data/animation/sequences/*.json` | A proven chain of actions you can drop into any card (kiss, toss, laugh) |
| Transition | `data/animation/transitions/*.json` | How one action hands off to the next |
| Look | `data/animation/looks/*.json` | The film style line (photoreal, card art) |
| Camera | `data/animation/cameras/*.json` | How the camera moves (follow pan, orbit, push in, rise, static) |
| Template | `data/animation/_templates/video-minimax.txt` | The prompt layout the video model expects |

## The loop

```text
bin\refresh.cmd Drakness --stage video --engine minimax --dry-run
bin\refresh.cmd Drakness --stage video --engine minimax
```

The first command runs prompt generation normally, then previews the workflow
and deployment phases; prompt generation may write changed prompts. For a
no-write prompt preview, use
`bin\prompts.cmd --slug Drakness --stage video --dry-run`. Keep `--dry-run`
on `refresh.cmd` to preview workflow and deployment after prompt generation;
remove it only when ready to apply those later phases. In ComfyUI: open the
workflow, check the image in the loader (it must exist in the
shared `input` folder, so copy the render there from `output` if needed), and run it.

## What the prompt looks like

The video model reads a structured prompt: a look line, a scene summary, a timestamped timeline, camera, audio and constraints.
The generator writes exactly that:

```text
Live-action cinematic fantasy film footage: photorealistic skin ...

Scene: The first frame shows Drakness Thorne, in an elegant gothic stone balcony ...

Timeline:
[0s-2s] Motion: Her eyes ignite with a steady amethyst glow ...
[2s-5s] Motion: Without pausing, she raises one hand, palm up ...
[5s-7s] Motion: Blending seamlessly out of the previous action, the amethyst smoke and radiant light swirl into ...

World: Everything in the scene is alive, not only her: whatever is in the setting moves naturally ...

The camera glides in a slow arc from left to right, following her movement and keeping her full figure in frame ...

Audio: a low, rising shimmer ...

Keep her face, hair, outfit, body proportions and the setting exactly as in the first frame; no new people, no cuts ...
```

## Recipe 1: add a motion piece

A motion is one reusable action. Real example, `data/animation/motions/magic/eyes-glow.json`:

```json
{
  "id": "motions/magic/eyes-glow",
  "kind": "motion",
  "name": "Eyes ignite",
  "seconds": 2,
  "beat": "{{Her}} eyes ignite with a steady {{MAGIC}} glow, the light brightening from the irises outward while {{she}} holds the camera's gaze.",
  "audio": "a low, rising shimmer",
  "tags": ["magic", "eyes"]
}
```

- **`beat`** is the action as one or two sentences: what starts, what changes, where it ends.
- **Tokens:** hero colours (`{{MAGIC}}`, `{{PRIMARY}}`, `{{METAL}}`) and pronouns (`{{she}}`, `{{She}}`, `{{her}}`, `{{Her}}`,
  `{{him}}`, `{{herself}}`) so the same motion works for any hero, female or male. `{{her}}` is possessive (his) and
  `{{him}}` is the object (him), so write "around {{him}}" and "{{her}} cheeks". Camera descriptions, card `world`,
  `audio` and `constraints` take the same tokens.
- **`seconds`** is its natural length; a card can override it per use.
- **`audio`** is optional and is joined into the card's audio line.
- Folders are families: `magic/`, `romantic/`, `candid/`. Add your own.

Good beats do one thing, say where it ends (so the next action can start from there), and avoid camera changes (the card owns
the camera).

## Recipe 2: add a card for art we made

Real example, `drakness/7_Video/glamour/drakness-video-staged-enchanted-evening.json` (shortened). It takes the plain Enchanted Evening render
and adds the magic the still left out:

```json
{
  "animId": "drakness-video-staged-enchanted-evening",
  "kind": "animation",
  "name": "Awakening",
  "heroArt": "data/art/heroes/drakn-sisters/drakness-thorne.json",
  "source": {
    "artCard": "drakness-scene-staged-enchanted-evening"
  },
  "look": "data/animation/looks/cinematic-photoreal.json",
  "audio": "a low, rising shimmer, a soft swell of energy, then a gentle chime; no speech",
  "template": "data/animation/_templates/video-minimax.txt",
  "actions": [
    { "motion": "data/animation/motions/magic/eyes-glow.json" },
    { "motion": "data/animation/motions/magic/raise-hand-cast.json", "transition": "flow" },
    { "beat": "The {{MAGIC}} smoke and radiant light swirl into a ring of glowing spectral moths circling {{her}} raised hand.",
      "seconds": 2, "transition": "blend" },
    { "motion": "data/animation/motions/magic/ambient-awaken.json", "seconds": 1, "transition": "settle" }
  ]
}
```

- **`source.artCard`** is the filename stem of the art assembly under the same hero, without its folders or `.json`.
  Moving that assembly to another valid folder keeps the link; renaming it requires updating the stem. The generator reads it and writes the short "Scene:"
  summary (outfit, setting, companion) from what we asked for, so you never retype it. The card never names the image to
  animate: you choose it in the workflow, and the prompt says so. The validator rejects `source.image`.
- **Where the card sits names everything.** File it beside the art it animates: the same hero folder, then `7_Video/` and the
  art's `5_Scenes` family (`poses` for an Alpha pose), named `<slug>-video-<the art card's name>`. The prompt follows that folder and name:
  `prompts/drakn-sisters/Drakness/7_Video/glamour/Drakness_Video_StagedEnchantedEvening.txt`, and the workflow saves its video in a
  subsection folder named the same way as the art (`7_Video/glamour/StagedEnchantedEvening/`). Add `-<motion>` to the file name only
  when one picture has several videos (`drakness-video-glamour-kiss-toss-laugh`). Cards have no `output` field; the validator rejects one.
- **`name`** is CamelCase; it fills the prompt's `{{NAME}}` token.
- **`animId`** equals the file name; the validator checks it.
- **`camera`** is optional: a camera piece (`"data/animation/cameras/orbit-reveal.json"`) or your own sentence. The default is a slow
  follow pan so the whole scene stays active; use `cameras/static.json` only when you want it locked off.
- **`world`** is optional text for the "World:" line, which tells the model the whole scene moves, not just her. The default covers
  flames, candles, smoke, water, foliage and creatures, and adds a moving companion when the art has one. For a plain studio
  image set `world` yourself (the studio examples do).

### The actions list

Each entry in `actions` can be any of these, in any mix:

| Form | Example | Notes |
| --- | --- | --- |
| Reusable motion | `{ "motion": "data/animation/motions/..." }` | Uses the motion's `seconds` unless you set `seconds` |
| Typed action | `"She gives the camera a playful wink."` | A plain string; lasts `defaultSeconds` (2) |
| Literal beat | `{ "beat": "...", "seconds": 3 }` | Typed text with its own length |
| Scene change | `{ "scene": "<piece path or literal text>" }` | Labelled `Scene:` and joined by a hard cut by default |
| Whole sequence | `{ "sequence": "data/animation/sequences/kiss-toss-laugh.json" }` | Expands into the actions it holds; its own `transition` joins it to the previous action |
| Together | `{ "motion": "...laugh.json", "with": [ { "motion": "...eyes-glow.json" } ] }` | Things that happen in the same moment: "...; at the same time, her eyes ignite" |

Each becomes its own `[start-end] Motion:` or `Scene:` line, with times added up for you.

### Transitions, so the clip does not skip

Each action after the first starts with a lead-in that tells the model to continue from where the last one ended. Set a
card-wide default with `"transition": "flow"` and override any single action.

| Name | Reads as | Use it when |
| --- | --- | --- |
| `flow` (default) | "Without pausing, ..." | One action runs straight into the next |
| `blend` | "Blending seamlessly out of the previous action, ..." | A softer, slower hand-off |
| `settle` | "As the previous motion settles, ..." | The last action should finish and rest first |
| `hold` | "After a brief held beat, ..." | A short pause on the final pose |
| `cut` | the line is marked `(hard cut)` | A deliberate new moment or setting |

You can also type your own: `"transition": "As her laugh fades, "`. If a join still looks like a jump, change that one
transition, or lengthen the action before it. To change what a named transition says, edit its file in
`data/animation/transitions/`.

## Recipe 3: animate an image we did not generate

When there is no art card (a photo, an image from elsewhere), describe the first frame yourself:

```json
{
  "animId": "drakness-anim-rooftop-wave",
  "kind": "animation",
  "name": "RooftopWave",
  "heroArt": "data/art/heroes/drakn-sisters/drakness-thorne.json",
  "source": { "describe": "{{HERO}} on a rooftop at sunset in a long black coat, hair blowing in the wind" },
  "look": "data/animation/looks/cinematic-photoreal.json",
  "template": "data/animation/_templates/video-minimax.txt",
  "actions": [ "{{She}} turns toward the camera and lifts a hand in a slow wave.", { "motion": "data/animation/motions/candid/hair-toss.json" } ]
}
```

`describe` becomes the "Scene:" line; use `subject` instead if you want to write the whole sentence yourself. A card always
needs a `heroArt`, which supplies pronouns and colour tokens and decides where the files are filed, so pick the closest hero.
Keep the description short: the video model sees the image, so you are only orienting it.

## Format, length and what this machine can do

The video model **stretches** the first frame to whatever size it is given, so the templates size the still themselves and nothing is squeezed. A card picks one with an optional `"format"` (the prompt header shows it as `Format:`):

| `format` | Template | Canvas | Use for |
| --- | --- | --- | --- |
| `reel` (default) | `ST6_MiniMax_Reel` | 9:16, 640x1152 (0.7 MP, steps of 32); the still is **cover-cropped** to it | Facebook reels and feeds |
| `match` | `ST6_MiniMax_Match` | the still's own shape, scaled to 0.95 MP in steps of 32 (a 944x1104 still gives 928x1088) | a clip that keeps the whole picture: cut-scenes, the title and key-art clips |

- A reel crops about a third off the width of a 944x1104 still (it keeps the centre), so frame the hero centrally, or use `match`.
  The size is set in the template, not in the card; there is no `size` any more. The committed
  `ST6_MiniMax_Reel` and `ST6_MiniMax_Match` files in `workflows/_templates/` are the current
  masters. Keep changes there and follow the workflow sync guidance in
  [`workflows/README.md`](../../workflows/README.md).
- Both run **turbo** (the 8-step LoRA) for **8 seconds** by default; the length of a card is the sum of its actions (7 to 9 s in
  the examples), and the workflow takes that value. Turn turbo off in the workflow for a slower, higher-quality run.
- Length and format are applied when a workflow is **created**. Changing them in a card later does not rewrite a workflow you
  already have; keep a custom copy under `_custom/<Kind>/` first if needed, then delete
  the generated copy and run `make --engine minimax --create` again.
- Game animation (animated cards, PNG sequences in Unity) is a separate, later approach; these templates are for reels and cut-scenes.
- The model also makes audio. Use the `audio` line (or the motions' audio) to say what you want, and `no speech` if you do not.

## Hand tuning without losing it

- To tweak one clip freely, save it under the workspace's `_custom/<Kind>/` folder in ComfyUI,
  then run `bin\pull.cmd -w "Workspace"` to mirror it without renaming.
  It lives under `workflows/_custom/<Workspace>/` and is never regenerated.
- If you keep making the same tweak, that is a motion, transition or look waiting to be written. Add it, regenerate, and retire
  the curated copy.

## Working with an AI assistant

```text
You are helping with the Sovereign Territories video pipeline. Read docs/art/tutorial-video.md and the files in data/animation first.
Rules: never edit prompts/ (generated). Reuse motions and transitions from data/animation where one fits; write a new motion piece
only for an action we will reuse. Beats are one or two sentences, state where the action ends, and never change the camera.
Use {{MAGIC}}-style tokens and {{she}}/{{her}} pronoun tokens, not names or fixed colours. Copy the shape of an existing card.
Task: <e.g. "animate Draknora's Signature scene: she raises the sword, the flame wraps the blade, she looks to camera and smiles; 8 seconds">.
Then run `bin\validate.cmd --scope data --check` and
`bin\prompts.cmd --slug drakness --video-only`; show me the generated prompt.
```

Check the generated timeline reads in the order you want, that each action ends where the next begins, and that the intro line matches the image.

## Troubleshooting

| Symptom | Try |
| --- | --- |
| Motion jumps between actions | `blend` or `settle` on that join, a `hold`, or a longer action before it |
| Face or outfit drifts | Shorter clip, fewer simultaneous actions, keep the constraints line, a source image with a clear face |
| Magic looks flat | A stronger beat ("glowing runes, arcs of light"), or use the `card-art` look instead of `cinematic-photoreal` |
| It ignores part of the timeline | Too much for the length: fewer actions or more seconds |
| Wrong file name | Names come from the source art card and the card's `name`; fix those |

## Checklist before you commit

- [ ] `bin\validate.cmd` passes (it checks every file the card names and every transition).
- [ ] `bin\prompts.cmd --slug drakness --video-only` ran and you read the generated prompt.
- [ ] The image you will animate is in the ComfyUI `input` folder.
- [ ] Workflows refreshed with `bin\refresh.cmd Drakness --stage video --engine minimax` and committed; generated workflows are tracked in git.
