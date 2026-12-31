# Art prompt slots: design

**Status:** proposed, for user review. Nothing here is built. The
direction comes from the December 30 Q&A with the user; the evidence,
audits and the user's words are in the
[consistency analysis](../analysis/art-slots/2026-12-30-generator-comfyui-consistency.md).
Work: PV7 to PV9 in the
[V2 prompts prototype plan](../plans/2026-12-22-art-workflow-v2-prompts-prototype.md#generator-and-comfyui-consistency-december-30-beacon).
It extends the
[runtime-choice prototype](art-base-sets.md#prompt-realization-and-runtime-choice-prototype-december-22)
and does not change the engine direction in
[art prompts and engines](art-prompt-engines.md).

Nothing in this design is final. It sets the direction; the rules are
expected to change in small steps as Qwen21 tests and the client work
show what renders well (user, December 30).

## Goal

The generator, `data/art`, the templates and the ST ComfyUI nodes and
panels share one vocabulary of prompt slots. The same slot has the same
token, label and list of choices everywhere, so that:

- a pre-generated workflow is fully populated and runs with ComfyUI's own
  Run;
- the client can swap a value in a swappable slot (for example Pose,
  Wearing or Footwear) from a published choice list, without the
  workflow being generated again for each value;
- what a template can and cannot accept can be read from the template.

## Rules

1. **A slot is a token plus a choice list.** Each slot has one token, one
   label and one kind of `data/art` piece that feeds it. A dropdown in the
   client lists the same pieces the generator can use.
2. **One line per slot.** A slot renders on its own line. A piece never
   embeds another slot's text: footwear describes only the footwear, a
   motion does not describe the outfit, an outfit does not describe the
   pose. Foot placement belongs to the pose.
3. **Default coupling.** A piece may name defaults for other slots: a
   motion names its expression and gaze, an outfit its footwear. Picking
   the piece brings those defaults along; each still renders on its own
   line and the card or the client can override it. Outfits without
   footwear get a default where one makes sense.
4. **Every template carries every standard slot** as an optional `?` line
   from the skeleton below. An empty value renders nothing and the model
   decides from the incoming image.
5. **A swappable slot always has a value at generation time**, its
   default, so the generator's dependent sentences (the `ALPHA_*` tokens)
   stay correct when the client swaps it.
6. **Curated scene beat lines stay as written** and lock the slots they
   cover.
7. **Negatives stay general.** Choices carry no negatives of their own.
8. **Split only what is worth swapping.** A separate slot is for something
   the user may want to override (in the GUI, or to fix a render with
   other options). Anything else may stay in a catch-all line, so the
   prompt does not grow labels the model does not need.
9. **Unwind combined tags slot by slot** as each becomes swappable, and
   check the rendered prompts against the ones from before.
10. **Templates hold structure, `data/art` holds description.** A template
    keeps the slot lines and the fixed task, keep and result sentences of
    its stage. Descriptive wording (camera and photography, gaze, stance,
    background, preserve policies, breeze) comes from pieces. A template
    declares its own generator facts (key-detail defaults, default
    pieces) in a header block inside the `.txt`, instead of the generator
    keying them on its file name.
11. **One template per stage and purpose.** Copies that differ only in
    pronouns, optional lines or the wearing piece are merged; the sex
    comes from a pronoun token and the variant from the card's pieces.
    The per-template audit is in the
    [analysis](../analysis/art-slots/2026-12-30-generator-comfyui-consistency.md#template-by-template-audit-beacon-december-30-night).

## Slots

`colour` is the standard spelling in labels (user, December 30).

| Slot | Label | Token | Choice source | Default from | First swappable |
| --- | --- | --- | --- | --- | --- |
| Pose | `Pose:` | `POSE` | `studio/views`, `motion/*` (one list) | | Yes |
| Expression | `Expression:` | `EXPRESSION` | `motion/expressions` | Pose | Yes |
| Gaze | `Gaze:` | `GAZE` | `motion/gaze` | Pose | Yes |
| Gesture | `Gesture:` | `GESTURE` | `studio/gesture` | | Later |
| Wearing | `Wearing:` | `WEARING` | `wardrobe/clothing`, `wardrobe/swimwear`, `wardrobe/armor` | | Yes (pilot) |
| Footwear | `Footwear:` | `FOOTWEAR` | `wardrobe/footwear` | Wearing | Yes |
| Headwear, Jewelry, Arms, Back | Same | Same | `wardrobe/*` | Wearing, where a card sets it | Later |
| Holding | `Holding:` | `HOLDING` | `wardrobe/props`, `wardrobe/weapons` | Wearing, where a card sets it | Later |
| Background | `Background:` | `BACKGROUND` | `backgrounds/*` | | Yes |
| Setting | `Setting:` | `SETTING` | `realms`, `themes` | | Later |
| Lighting | `Lighting:` | `LIGHTING` | `studio/lighting` | | Yes |
| Camera | `Camera:` | `CAMERA` | `studio/framing` (758 cards); `edits/policies/framing-*` (82 cards, a second home to fold in) | | Later |
| Framing | `Framing:` | `FRAMING` | Card category data; only `cards/card-art.txt` uses it. Hero templates carry framing in `Camera:` | | Later |
| Build | `Build:` | `BUILD` | Hero physique | | Test subjects |
| Bust or chest | `Bust:` or `Chest:` | `BUST`, `CHEST` | Hero physique | | Test subjects |
| Legs | `Legs:` | `LEGS` | Hero physique | | Test subjects |
| Body (catch-all) | `Body:` | `BODY` | Remaining physique fields and distinguishing marks | | No |
| Skin | `Skin:` | `SKIN` | Hero palette | | Later |
| Hair | `Hair:` | `HAIRSTYLE` | Hero palette | | Yes |
| Hair colour | `Hair colour:` | `HAIR_COLOUR` | Hero palette; `cosmetics/highlights` | | Later |
| Eyes | `Eyes:` | `EYE` | Hero palette | | No |
| Eye effect | `Eye effect:` | `EYE_EFFECT` | Hero or scene | | Later |
| Makeup | `Makeup:` | `MAKEUP` | `cosmetics/makeup` | | Later |
| Effects | `Effects:` | `EFFECTS` | `wardrobe/effects` | | Later |
| Palette | `Palette:` | `PALETTE` | Hero palette | | No |
| Companion | `Companion:` | `COMPANION` | Scene or card | | No |
| Photography | `Photography:` | `PHOTO_STYLE` | `studio/photography` | | No |

Notes:

- **Labels.** One label per slot and one slot per label. Most labels are
  one word; a related slot uses the standard word plus one qualifier
  (`Hair colour:`, `Eye effect:`), following the user's `Hair <qualifier>:`
  idea. Today's templates already use a few two-word labels (`Legs & feet`,
  `Neck and shoulders`, `Studio backdrop`), so spaces are not new. The
  exact qualifier words are still open.
- **Retired labels.** Environment, Location, Studio backdrop, Background
  and lighting, Clothing, Legs & feet, Legs and feet, Figure, Physique and
  Shot. `Result:` stays a fixed sentence, not a slot.
- **Body split.** Hero physique blocks today hold `build`, `torso`, `bust`,
  `arms`, `hips` and `legs` (female) or `build`, `chest`, `arms`, `waist`
  and `legs` (male), plus `distinguishingMarks`. Build, bust or chest, and
  legs get their own lines; the rest stays in the catch-all `Body:` line.
  The female or male field list comes from an explicit field on the hero,
  not from whether a `bust` field exists. Named heroes keep their body
  values fixed; the generic test subjects (Female, Male, Sarazin, Nizaras)
  can swap them.
- **Not slots.** `KEY_BLOCK` (critical details), `KEEP_LINE`, `STRIP`,
  `EXTRAS`, `BREEZE`, `EDIT_TASK` and the `ALPHA_*` sentences are
  generator-built instructions. They stay as template text or join the
  task sentence. Whether key-detail lines and slot lines should share one
  label set is open.

## Template skeleton

Every hero template draws its slot lines from this list, in this order.
Fixed instructions (the task, preserve and result sentences) stay
template text around them.

```text
{{EDIT_TASK}}
?Likeness: {{LIKENESS}}
?{{KEY_BLOCK}}
?Build: {{BUILD}}
?Bust: {{BUST}}
?Legs: {{LEGS}}
?Body: {{BODY}}
?Skin: {{SKIN}}
?Hair: {{HAIRSTYLE}}
?Hair colour: {{HAIR_COLOUR}}
?Eyes: {{EYE}}
?Makeup: {{MAKEUP}}
?Wearing: {{WEARING}}
?Headwear: {{HEADWEAR}}
?Jewelry: {{JEWELRY}}
?Arms: {{ARMS}}
?Back: {{BACK}}
?Holding: {{HOLDING}}
?Footwear: {{FOOTWEAR}}
?Pose: {{POSE}}
?Gesture: {{GESTURE}}
?Expression: {{EXPRESSION}}
?Gaze: {{GAZE}}
?Background: {{BACKGROUND}}
?Setting: {{SETTING}}
?Lighting: {{LIGHTING}}
?Camera: {{CAMERA}}
?Framing: {{FRAMING}}
?Palette: {{PALETTE}}
?Effects: {{EFFECTS}}
?Eye effect: {{EYE_EFFECT}}
?Companion: {{COMPANION}}
?Photography: {{PHOTO_STYLE}}
{{RESULT}}
```

A male template uses `?Chest: {{CHEST}}` in place of the bust line.

With the slot registry below, the template holds only `?{{TOKEN}}` on
each line; the labels shown here are what the generator renders.

## Labels are a rendering choice

The slot (its token and choice list) is the contract. The label in front
of it is how the generator renders that slot for an engine. Qwen21 reads
prompts more literally than earlier Qwen, and it is not yet known whether
leading `Label:` words help it, or whether plain sentences or one
paragraph work better (user, December 30). A later generator flag may
therefore render the same slots without labels, with sentence openers,
or joined into paragraphs, for engine tests. The slot list and the
client choice lists stay the same in every form. These tests belong to
the Qwen21 trimming analysis (PV2) and wait for real renders; until then
templates use labelled lines.

## Client choices

- A published choice list holds each piece's rendered text, its default
  coupling and the palette values it needs. Palette tokens are resolved
  for the hero, fallbacks included, and nested tokens (`{{FOOTWEAR}}`
  inside wearing, `{{PRIMARY}}` inside footwear) are expanded one level.
- Expressions and motions are global lists from the catalog. Wardrobe
  lists are curated per set or base set (for example dresses and gowns for
  the female base set, with swimwear added by a set). How a set names its
  subset is open.
- The pilot is Female `1_Alpha/4_Outfits`: one workflow with Wearing and
  Footwear dropdowns, in place of one workflow per outfit (PV8).

## Slot registry: labels live in configuration (user, December 31)

Templates stop spelling labels. A template line holds only the token
(`{{POSE}}`, or `?{{POSE}}` when optional); the generator renders it as
`Pose: <value>` from one shared slot registry. The registry is the single
home of each slot's:

- id and token;
- one **active keyword**, the label the generator writes (`Background:`),
  and any number of **legacy keywords** still recognised for the same slot
  (`Environment:` for Background; `Legs and feet:` and `Legs & feet:` for
  their slot);
- choice source in `data/art`;
- punctuation and whether the slot is swappable.

The generator renders labels from it, the swap node and the panels find
slots with it, and it is published to the installs with the choice lists.

Active and legacy keywords:

- The generator always writes the active keyword.
- The swap node and the panels recognise a slot by its active or any
  legacy keyword. A swap replaces the value after the keyword and keeps
  the keyword the line already has, so a hand-made prompt changes only
  where a choice was made.
- A prompt with two lines for one slot (for example both `Background:`
  and `Environment:`): ST Upgrade merges them into one line under the
  active keyword, in place or as a copy, and the user edits the merged
  text by hand afterwards. Only a prompt that was not upgraded can still
  hold a duplicate; the swap node then reports it and leaves that slot
  unswapped rather than stopping the run.
- Renaming a label moves the old active keyword to the legacy list. Adding
  a slot or a legacy keyword is a registry change, not a template change.
- ST Upgrade's read-only report lists legacy keywords it finds; rewriting
  them to the active keyword is a separate, explicit choice.

Registry flags per slot (besides keywords and choice source):

- `swappable`: whether the client offers a dropdown for it.
- `keyword`: whether the generator writes the keyword in front of the
  value or only the value (a non-swappable slot may go without one; a
  swappable slot always keeps it, or it cannot be found again).
- A `data/art` card or set may override the keyword setting for its
  workflows where a render needs it.

## Compliance: the generator and ST Upgrade as compilers

Both read prompts against the registry and report drift, so templates,
`data/art` and curated workflows can be kept aligned over time
(user, December 31):

| Finding | Generator (templates and cards) | ST Upgrade (any workflow) |
| --- | --- | --- |
| A `{{TOKEN}}` not in the registry | Report | Not applicable (no tokens) |
| A `Keyword:` line not in the registry, active or legacy | Report | Report |
| A legacy keyword | Report (a template should not have one) | Report; rewrite to active on request |
| A slot line in a template with fixed text beside the token (`Environment: Replace the incoming background with {{BACKGROUND}}.`) | Report: the text belongs in `data/art` or the task sentence | Not applicable |
| A keyword the template spells itself instead of the registry rendering it | Report | Not applicable |
| Two lines for one slot | Error (a template must not) | Merge into one active line |

Reports start as warnings so existing templates keep generating; a
finding becomes an error once the PV10 refresh has cleared it. New
keywords found this way are either added to the registry or fixed at the
source. A label-free rendering for Qwen21 tests becomes a registry
option, with the caveat that a slot rendered without a label cannot be
found again at run time, so swappable slots keep a label.

Template work this implies (the PV10 refresh): today 78 tokens across 36
templates sit inside sentences rather than on their own slot line, and
labels vary. `scene-replace-reference-human.txt` shows the kinds:
`Environment: Replace the incoming background with {{BACKGROUND}}.` (task
wording around a slot: the task part moves to the template's edit
sentence and the line becomes `{{BACKGROUND}}`), `Legs and feet:` (an
old label), and bare `{{REALM}}.`, `{{EFFECTS}}`, `{{EYE_EFFECT}}` (slots
without labels).

Names: nodes, modules and files are named for what they are, never
`POC` or `prototype`, so nothing is renamed when the trial becomes the
product (user, December 31).

## Runtime swap nodes (proposal, December 31)

The user's direction (December 31): the workflow holds one complete,
runnable prompt, and swapping is a step it passes through, modelled on
the prompt-rewrite switches in the Ideogram and SenseNova templates.

**What those templates do** (`workflows/_templates/ST2_Ideogram_Edit_V2.json`,
`ST2_SenseNova_Edit_V2.json`, read December 31): a multiline prompt
primitive feeds both a rewriter (`Ideogram46MagicPrompt`, or
`TextGenerateV2` with a system prompt) and the `on_false` input of a
`ComfySwitchNode`; the rewriter feeds `on_true`; a `PrimitiveBoolean`
("Magic prompt", "Enable PE") drives the switch, and the boolean is a
subgraph input. ComfyUI's switch inputs are lazy
(`comfy_extras/nodes_logic.py`, `check_lazy_status`), so the rewriter runs
only when it is switched on. A `PreviewAny` shows the text actually used.

**Proposed ST nodes** (names to be agreed with Harbor):

| Node | Role |
| --- | --- |
| ST Prompt | Holds the complete prompt as written: generated, hand-made or edited by hand. It always runs as is. |
| ST Prompt Swap | Takes the prompt and outputs the prompt to encode. Widgets: an on/off toggle, then one choice per swappable slot (Pose, Wearing, Footwear, Background, Lighting, Expression, Gaze, later more). Each defaults to `Use current`; `None` empties the slot (the generator's `"off"`). A free-text override field takes `Label: value` lines for anything typed by hand. Outputs: `prompt`, and `variant` for the prefix node. |

Rules:

- **Exact pass-through.** With the toggle off, or every choice at
  `Use current` and no override, the output is the input string unchanged,
  byte for byte. Only a chosen swap touches the text.
- **Swap by label line**, found at run time, so moved lines and older
  hand-made prompts work. A label the prompt lacks is reported, and its
  choice is ignored (or, by an explicit option, appended as a new line). A
  duplicated label is reported, not guessed. Old labels map through an
  alias list (`Environment` as Background).
- **One Python module** for the slot rules (labels, aliases, line find and
  replace, choice rendering), shared like Harbor's
  `tools/naming/prefix_naming.py`: the generator uses it to write prompts,
  the node at run time, and the panels through a server route, so the
  JavaScript never parses prompts itself.
- **Choice lists are published data**, like `st-engine-choices.json`: a
  `st-slot-choices.json` built by deploy from `data/art` (catalogues,
  `_set` and `_base_set` lists, directory pointers). The node's dropdowns
  read it. Open: palette tokens inside a choice (`{{PRIMARY}}`) depend on
  the hero, so either the list is per set with values resolved, or the
  node resolves tokens from a published palette.
- **The selections are the record.** They live in the node's widgets, so
  a saved workflow, an output image's embedded workflow and a re-run all
  show what was swapped. No separate span record is needed.
- **Prefix:** the swap node's `variant` output feeds the prefix node's
  variant field, so a chosen pose names the output on a plain Run too.
- **Negatives stay general** (rule 7) and pass through.
- **Subgraph later.** First as visible nodes in the new V3 templates; hide
  them in a subgraph once the behaviour is settled.

**Panels (ST Queue, Queue Folder, Batch).** The panels do not rewrite
prompts; they set the swap node's widgets in each job they build, as they
already set the prefix node's fields.

- When several workflows are selected, the panel asks the server route
  which slots each one has, and shows the union with a count ("Background:
  7 of 12 workflows"). A selection is sent to every job whose prompt has
  that slot; the others run unchanged and the panel reports them.
- A job may combine a workflow, an image and selections; the panel's own
  text fields can supply `Label: value` overrides that go into the
  node's override field.
- Combinations that make no sense (a background swap on a studio-only
  stage) are left to the user to judge at first; rules are added only
  where real use shows a need.

**Older workflows.** ST Upgrade (and deploy `convert`) insert the two
nodes in front of the existing prompt, moving its text into ST Prompt
unchanged, after a read-only report of the slots it found.

**Open, with Harbor:** the order relative to compose's per-engine
rewrites (FireRed moves Signature's `Environment:` line into a
`Background:` sentence; the swap should run on the labelled text before
any such rewrite, or compose must keep labels intact), and how compose and
upgrade find the prompt once it lives in ST Prompt instead of the engine
subgraph.

## Open questions

- The exact qualifier words for related labels (`Hair colour:`,
  `Eye effect:` and any more), and whether key-detail lines use the same
  labels.
- How a set or base set limits a choice list.
- Whether line order matters on Qwen21, and whether labels help or hurt
  (PV2, with renders).
- Hand-curated prompts (user, December 31). A hand-written template `.txt`
  that uses the skeleton's slot lines and tokens works as is: a card names
  it and the generator records its slots like any other. Two gaps remain:
  generator facts still keyed on template file names (rule 10's header
  block removes them), and hand-made workflows edited in ComfyUI, which
  have no generator record of their slots. Beacon now proposes finding
  every slot by its label line at run time, generated or not (see
  "Runtime swap nodes" above); this needs labelled, one-line-per-slot
  prompts.
