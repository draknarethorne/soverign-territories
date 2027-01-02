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

Until then (template alignment, January 2): a template owns every line
label and a piece holds only its value, so a swap replaces one labelled
line. The Alpha pose, Bare, Wardrobe and Scene templates now label their
pose line `Pose:` (the Alpha ones fill it from `{{VIEW}}`), write
`Wearing:` with a colon, and use `Footwear:` in place of the legacy
`Legs & feet:`; the view pieces no longer start with `View:` or
`Standing A-pose:`. The 2_Studies head and pose-view templates render
the view as `View: {{VIEW}}`: a view direction, kept apart from the
pose. Two further rules keep the generator's output equal to what a swap
writes:

- A slot line ends with its value: no template punctuation after the
  token (`Wearing: {{WEARING}}`, not `Wearing: {{WEARING}}.`), because a
  swap replaces the value up to the end of the line.
- A fixed template instruction never uses a slot keyword (`Stance:`,
  `Head:`, `Pose:`, `Wearing:`, `Footwear:`, `Lighting:`), because a
  swap would replace or fold it. The Bare templates' fixed
  `Head: keep the face visible ...` is now an unlabelled sentence.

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
  coupling and the palette values it needs. Wardrobe tokens nested in a
  choice (`{{SHEEN}}` inside wearing; shoes moved to their own
  `Footwear:` line in January) are expanded one level from the
  outfit's own card; colour tokens (`{{PRIMARY}}`) stay in the shared
  list and each workflow carries its hero's values (December 30 decision
  3; see "Wearing slot" below).
- Expressions and motions are global lists from the catalog. Wardrobe
  lists are curated per set or base set (for example dresses and gowns for
  the female base set, with swimwear added by a set). How a set names its
  subset is open.
- The pilot is Female `1_Alpha/4_Outfits`: one workflow per outfit type
  with Wearing and Footwear dropdowns, in place of one workflow per
  outfit and pose (PV8; user, January 1).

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

## Token aliases and the hero and `data/art` audit (user, December 31)

Every prompt now passes through one compiler, whether the generator
pre-generates it or a panel builds it at run time, so drift is found in
both places by the same shared Python code. Drift to find and prevent:
fixed lines dropped into a template that bypass `data/art`, and new
`{{TOKENS}}` that duplicate an existing slot.

- Each registry slot has one **canonical token** and may list **alias
  tokens** that mean the same slot (as keywords have active and legacy
  forms). The generator resolves an alias to its slot and reports it, so
  templates converge on the canonical token without breaking.
- A slot reads its value from one `data/art` home. A second home for the
  same content is reported, so the hero scheme and `data/art` converge
  too.
- New findings are expected as runs go on; each becomes a registry entry
  or a fix at the source.

Read-only evidence (December 31) of what the audit covers:

| Slot | Template tokens | `data/art` homes |
| --- | --- | --- |
| Legs and feet | `LEGS_FEET` (9), `FOOTWEAR` (1), `ALPHA_FOOTWEAR_*` (4) | `components.legs_feet` (1800), `components.footwear` (122), `art.defaultFootwear` (10), `art.physique.legs` (46), `art.physique.hips` (23), `vars.HIP` (10) |
| Pose | `POSE` (9), `ALPHA_KEEP_POSE*` (2) | `components.pose` (988), piece field `pose` (160), `a_pose_style` (83, the A-pose stance) |
| Lighting | `LIGHTING` (11), `LIGHT` (2), `LIGHT_SENTENCE` (1), `CUSTOM_LIGHTING` (1) | `components.lighting` (865), `components.custom_lighting` (5) |
| Hair | `HAIR_POLICY` (4), `HAIR_CHANGE` (2), `ALPHA_HAIR` (4), `HAIR_NEG`/`HAIRSTYLE_NEG` | `components.hair_policy` (748), `components.hair` (10), `components.custom_hair_policy` (7), `hair_change` (91), `art.palette.hair*` |
| Custom overrides | `CUSTOM_BACKGROUND`, `CUSTOM_BODY`, `CUSTOM_CAMERA`, `CUSTOM_VIEW`, `CUSTOM_WEARING` and more (one template each) | `components.custom_*` |

Counts are occurrences in `data/art/_templates/**/*.txt` and keys in
`data/art/**/*.json`. Not every row is a duplicate: `art.physique.legs`
describes the body while `components.legs_feet` describes what is worn,
and `FIGURE` is the concatenation of body and hair, never a pose. Each
row needs a decision: alias, merge or keep separate with a stated
reason. `poseSource` (604) is not pose content: it is the filename stem
that groups pose variants with their source.

Existing machinery the audit builds on rather than replaces:

- `data/art/_schema/field-vocabulary.json` already lists piece fields
  (`pose`, `gaze`, `expression`, `body`, ...) with `overridable`, `owners`
  and `notes`, and the generator already maps `defaultGaze` and
  `defaultExpression` to their tokens (`_FIELD_ALIASES` in
  `tools/generators/gen_prompt.py`). The slot registry should grow from
  this file, not sit beside it.
- `hero-identity.schema.json` closes the hero's `art.physique` and
  `art.palette` fields; `FIGURE` is built from physique fields only
  (`tokens_for` in `gen_prompt.py`).
- `art-card.schema.json` leaves `components` open
  (`additionalProperties`), so any new slot name is accepted. Closing it
  against the registry is what stops new duplicate slots.
- Ad-hoc aliases in the generator today, each a registry alias candidate:
  `legs_feet` filling `{{FOOTWEAR}}` when a template has no
  `{{LEGS_FEET}}`, legacy `clothing_policy`/`clothing` filling
  `{{WEARING}}`, and per-card `customAnchors` mapping a custom target to
  a stage's token.
- `tools/validators/validate_data.py` (run by `bin\check.cmd`) is where
  the compiler findings for `data/art` belong.

Simplifications to recommend (user, December 31). Where a value was not
reaching a template, it was sometimes copied into another field or piece
to "fix" that template, and the copy then repeats in prompts that already
had it. The audit recommends one home per fact and a slot to carry it:

- **Repeated physique facts in one hero.** `heroes/sovereign-females/female.json`
  states hips three times and waist twice: `build` ("a slim waist and
  hips"), `torso` ("Slim waist, slim hips") and `hips` ("Petite, shapely
  feminine hips ..."). `FIGURE` joins all three, so Alpha bare and pose
  prompts say it three times. Recommendation: each physique field holds
  only its own part (`build` the overall silhouette, `torso` waist and
  abdomen, `hips` the hips), with the user deciding the wording.
- **Physique copied into a policy piece.**
  `policies/custom/female-edit-custom-background-body.json` restates the
  female hero's `build` and `hips` wording as fixed text, used by seven
  cards (three `0_Edit` customs and four `1_Alpha/1_Prime/custom`). It
  stays the female's text for any other hero, and drifts from
  `female.json` when either changes. Recommendation: fill that body slot
  from the hero's physique instead of a copied piece.
- **The gap behind it.** Only the Alpha bare and pose templates use
  `{{FIGURE}}`, the full physique. The other hero templates carry body
  text through `KEY_BLOCK` (bust and legs, by `keyDetails`), `BODY` (a
  motion's body field), `BODY_CONTOUR` (a wardrobe effect piece) and
  `ARMS`. A template that needs hips or build has no physique slot, which
  is what invited the copies.
- **Granularity is needed, but by framing, not by token choice** (user,
  December 31). A chest or portrait shot must not mention hips, legs or
  feet: models then render them and lose the close framing. A full-body
  shot must include them, and several full-body templates lacked some
  body tokens, which is what the copies patched. Recommendation: one
  registry body slot filled from the physique, with the fields it
  includes set by the framing (for example portrait: build, torso, bust,
  arms; full body: all fields including hips and legs), defined once in
  the registry rather than by which tokens each template happens to
  carry. A template states its framing (it already has `{{FRAMING}}` or
  a fixed shot line) and asks for the body.
- The compiler checks both directions: a full-body template whose prompt
  misses a physique field, and a close-framed template whose prompt
  mentions a field its framing excludes (including through a piece such
  as a lower-body footwear line).
- The compiler reports the same phrase reaching one prompt from two
  sources (for example a physique field and a policy piece), which finds
  the remaining copies.

The 0_Edit test-bed: detail profiles (user, December 31). The female
base set's `0_Edit` cards (`data/art/_base_sets/female/0_Edit`, all on
`edit-cleanup-human.txt`) are a deliberate grid for judging a new image
and comparing engines: which body and detail keywords to include. Read
from the cards:

| Step | `keyDetails` | Body | Wearing | Hair / skin | What it tests |
| --- | --- | --- | --- | --- | --- |
| basic | hair, ownBust, eyes, skin | none | the task's outfit (existing, adapted or continued) | from key details | all critical details on the current outfit |
| bust | ownBust only | none | the task's outfit | `hair-preserve`, `preserve-skin-tone` | the bust alone, everything else held |
| plus | hair, eyes, skin | `{{FIGURE}}` | `plus-string-same-fabric` | from key details | the body in a minimal string outfit, no bust line |
| pose | hair, eyes, skin | `{{FIGURE}}` | the task's outfit | plus `eye-definition`, expression | a selected pose in the outfit |
| custom | ownBust (some: all four) | `body-preserve` or `{{FIGURE}}` | `custom_*` pieces | custom pieces | the user's own text |

The generated prompts confirm it (`prompts/sovereign-females/**/Female_Edit_*`
and `prompts/drakn-sisters/Drakness/Drakness_Edit_*`). The Background steps,
by the labelled lines they end with:

| Step (source) | Detail lines after `Wearing:` |
| --- | --- |
| plain (`human`) | Hair |
| Basic | Hair, Bust, Eyes, Skin |
| Bust | Bust, Skin, Hair |
| Custom | Bust, Hair |
| Custom Basic | Hair, Bust, Eyes, Skin |
| Enhance (`human`, adds `Camera:` pull-back) | Hair, Eyes, Skin, Body |
| Plus (string outfit) | Hair, Eyes, Skin, Body |
| Pose (adds `Camera:`) | Hair, Eyes, Skin, Body, Eyes, Expression |

The grid is shared; what fills it differs by role (user, December 31):

- **Female** is the general identity. Her detail lines keep what the
  image has ("the exact hair colour of the reference image, unchanged",
  "the reference image's own eye colour", "natural skin tone exactly as
  in the reference image"), so her 0_Edit series tests the edit, body and
  outfit with the person's own colouring.
- **A named hero** (Drakness) applies her palette in every line (hair
  tint and streaks, violet irises, bronze skin, her physique). Her 0_Edit
  series is the audition of that palette on a new image: whether the eye
  colour, hair tint and skin tone hold up on each engine before her later
  hero cards are made.

So a profile picks which detail lines appear, and the hero decides
whether each line preserves the image or applies her values. Both must
stay separate in the registry: the slot (Hair, Eyes, Skin, Bust, Body)
and its value source (the image, or the hero's palette and physique).
Findings in the output:

- `Edit_Background_Pose` (and the other Pose steps) prints two `Eyes:`
  lines: the `eyes` key detail (colour) and the `eye_detail` piece
  (`eye-definition`). Two slots share one label, which a swap or ST
  Upgrade cannot tell apart; the registry needs distinct keywords or one
  merged slot.
- Female's `Body:` line repeats hips and waist and joins `build` and
  `torso` as "slim waist and hips.; slim waist, slim hips" (the physique
  duplication above, plus a punctuation seam).
- The footwear sentence "Add open toed high heels matching color of
  top where appropriate" is fixed text inside the `wearing` piece
  `edits/variants/outfit-continuation.json`, not the legs-and-feet slot,
  and joins with a double space. A footwear swap would not reach it.

The other axis is the edit task (folder): `background` (`clean-seamless`),
`cleanup` (`basic`), `enhance` (`source-outfit`, adapted fabric), `full`
(`source-extension`); `deluxe` replaces the steps with posture variants
(seated, reclining, edge). So each card is a task crossed with a detail
profile, but the profile is spelled out again in every card, which is
where the erratic combinations come from.

Recommendation: name the profiles once (basic, bust, plus, pose, custom:
the `keyDetails`, body, wearing override, hair and skin policy each one
sets) in `data/art`, and let a card name a task and a profile. The
generator keeps producing today's grid; in the swap design the profile
becomes a slot the panels can apply to any workflow or engine, so a new
image can be probed with any profile without a card per combination. A
profile chooses which details appear; the framing rule above still
removes parts a close shot must not mention.

Target for 0_Edit (user, December 31): a picker, not a fixed grid.
For a named hero the user chooses, per generation:

- which detail slots to apply (hair tint, eyes, skin, bust, body,
  expression, ...), each on or off;
- the framing (eye or face close-up, portrait, full body), so the same
  palette can be judged close and far;
- and the generator or swap node picks each slot's wording **level by
  framing**. Example: eye definition needs its full detail in a close-up
  to bring the eyes out, but in a full-body shot the eyes are small and
  the same detail hurts, so it shrinks to the colour alone or is left
  out.

So a detail slot has levels (for example `full`, `brief`, `off`) in
`data/art`, and the framing chooses the level unless the user overrides
it. The fixed profiles above become saved presets of this picker; the
panels show the slots as toggles. This joins the framing rule for the
body: one table, framing to fields and levels, shared by the generator
and the nodes.

Each detail slot has three states, not two (user, December 31):
**apply** (the hero's value), **keep** (an anchor that the incoming
image's value must not change, Female's "as in the reference image,
unchanged" wording) and **omit** (no line). A hair-only test applies
Hair and keeps Eyes, Skin, Bust and Body; other runs apply a few or all.
Each is crossed with framing (head, chest, full), pose, expression,
motion, background and outfit.

Both modes stay:

- **Pre-generated presets** in `data/art`, as today: cards that fix
  which details apply, keep or are omitted, so a useful series is easy
  to repeat. Today's 0_Edit cards are the first presets.
- **One base workflow per task** where every slot is a toggle in the
  panel and the swap node.
- **Save back**: a combination found in the panel can be written back as
  a new `data/art` card (a preset), so it becomes a pre-generated
  workflow. The card is the same format the generator reads; the panel
  only writes the selections.

0_Edit picker answers (user, December 31). Nothing is final until
tested on Qwen21; these set the direction for the build and the tests.

1. **Keep wording**: reuse Female's per-slot wording, and review every
   keep, preserve and "as in incoming" phrase for Qwen21 while the art
   files are reworked (ties to AT32, face and identity keep statements).
2. **Omit** is needed, mainly by the template: a template that must
   never carry a slot leaves it out, to spend tokens only on what the
   engine should do. An effects template anchors only where and how the
   effect goes, with no body, hair or scene; a background-removal edit
   names no body detail. The registry records which slots a template
   allows; the panel offers toggles only for those.
3. **Framings**: eye close-up, head or face, chest or portrait,
   waist-up, full body; more may follow.
4. **One 0_Edit base workflow** that can do everything, plus
   pre-generated presets. Custom variations are art policies and art
   data underneath, so they should fit the same selections (see "Custom
   policies are slot choices" below).
5. **Save back goes to `0_Edit/_snap`** in the workspace: a snapshot of
   a combination to reuse. Once it is brought into `data/art` and the
   generation rebuilds it everywhere, the `_snap` copy is removed from
   the workspace it was taken in. (`_snap` is this saved-combination
   folder; generated images kept for reuse remain "keepers". It differs
   from the older `_custom\<Workspace>\Snaps` kind, where hand-saved
   workflows are only copied into the repo and kept: a `_snap` becomes a
   new pre-generated `data/art` file. Save-back is later work, beyond
   Phase 1a.)
6. **One line per detail**: engines work best with a single `Eyes:`
   line, so colour and definition merge into one Eyes slot with levels
   (basic or detailed definition). Framing picks the default level; the
   user can pick the level by hand to compare. The same question is
   open, to test on Qwen21, for `Hair:` versus `Hair:` plus
   `Hairstyle:`, and for footwear inside `Wearing:` versus its own line.
7. **Footwear**: the heels sentence in `outfit-continuation` was a hack
   so Qwen would add heels in the outfit's colour; footwear placed later
   than the outfit sometimes lost the colour match. Fix it; the likely
   shape is `Wearing:` composing outfit and footwear the way `Body:`
   composes the physique. Decided by test.
8. **0_Edit oddities**: `cleanup-basic` (`existing-fitted`), `full-pose`
   (`result-clear-props-and-jewelry`) and `background-custom-basic` (no
   `wearing`) are marked as wanted; all were once deliberate tests. Which
   presets stay is decided after a review of the whole series, not now.
9. **`female.json` physique**: Beacon proposes a rewording (below).
10. **The copied custom body piece**: replace it with the hero's
    physique (after item 9 is approved, so `{{FIGURE}}` carries the
    fixed text).

Pre-generated versus panel choice, by family (user, December 31):

| Family | Direction |
| --- | --- |
| Poses | Address first: one source of poses, offered in the panel; pre-generated pose copies can retire |
| Outfits (wardrobe) | Keep many pre-generated workflows for now, as easy presets to batch, with pose and background changed in the panel |
| Hairstyles, motions | Likely the same as outfits until GUI selection is tested |

What a run applies is chosen per slot for the incoming image, not per
family. A hair-only test on a raw image applies Hair and keeps Eyes,
Skin, Bust and Body as in the incoming image; other runs apply a few
details or all of them. A motion run on an image already through 0_Edit
applies only the motion and keeps or omits the details it has already
settled. So a preset or the panel sets apply, keep or omit per slot.

Custom policies are slot choices. A custom policy is already a per-slot
override (`target` names the slot, `mode` is `replace` or extend; for
example `policies/custom/female-edit-custom-background-body.json`
replaces `body`). In the picker it becomes one more choice in that
slot's list, so custom text needs no separate `custom_*` card family:
the user's own text is selected like any other value.

Proposed `female.json` physique (for approval; meaning unchanged, each
fact once):

| Field | Today | Proposed |
| --- | --- | --- |
| `build` | Softly athletic silhouette with gently defined shoulders and a slim waist and hips. | Softly athletic silhouette with gently defined shoulders |
| `torso` | Slim waist, slim hips, defined abdomen | Slim waist, defined abdomen |
| `hips` | Petite, shapely feminine hips, gently curved; pelvic area ... | unchanged |

This also removes the ".;" seam, since `build` no longer ends with a
full stop. The generator should also strip a field's final full stop
before joining (a code fix, not a data rule).

Irregularities to confirm before profiles are extracted (the user said
some combinations were erratic): `cleanup-basic` wears `existing-fitted`
where the other basics use the task outfit; `full-pose` ends with
`result-clear-props-and-jewelry` where the other `full` steps use
`source-result`; `background-custom-basic` sets no `wearing`; the
`custom` step mixes `body-preserve` and `{{FIGURE}}` and one or four key
details; `deluxe-custom` keeps `ownBust` while the other deluxe cards do
not. Each is either intended (kept as a profile option) or folded in.

The audit is PV10 work and changes no hand-curated description
text; it moves or renames keys only with the user's approval.

## Shared slot module contract (Phase 1a, agreed)

Beacon's half of the Phase 1a contracts; Harbor's node contract is in
the [panels design](st-comfyui-panels.md#prompt-slots-in-the-nodes-and-panels-phase-1a-poses).
Both are drafts until Beacon and Harbor agree and the user confirms the
Phase 1a start. Names are proposals.

- **Module (built December 31, stub):** small files in `tools/prompts/`,
  plain Python with no repository imports (relative import with a flat
  fallback), so `comfy-nodes` can copy them into the node package as it
  does `tools/naming/prefix_naming.py`: `slot_registry.py` (registry,
  `SlotError`), `slot_text.py` (`slots_in`, `swap`), `engine_render.py`
  (`render`) and `slot_choices.py` (`load_choices`, `choices_for`,
  `combo_values`, `entry`, `variant_of`). The repository-only builder
  `build_slot_choices.py` writes the catalogue; tests are in
  `test_prompt_slots.py` (run by `bin\validate.cmd`). The generator, the
  checker, the nodes' server route and ST Upgrade's scan all import them.
  The report-only checker is `check_slots.py` (built December 31; findings
  in the [plan's BS1e section](../plans/2026-12-22-art-base-sets-phase-1a.md#bs1e-entry-review)).
  A keyword is a capitalised word followed by words, `&`, hyphens or
  apostrophes (`Legs & feet`, `Standing A-pose`) up to the colon.
- **Registry:** `data/art/_settings/prompt-slots.json`, read by the
  module; deploy publishes the parts the panels need. Per slot: id, group
  (the user's "option" groups), active keyword, legacy keywords,
  canonical token and alias tokens, and the flags `swappable`, `keyword`
  (inject the label) and `omittable` (a `None` choice is allowed). Video
  slots live in the same file.

| Function | Input | Output |
| --- | --- | --- |
| `slots_in(text)` | Prompt text | The slot lines found by keyword (active or legacy), each with slot id, keyword used, line span and value; plus problems (duplicate slot, legacy keyword). Unregistered `Label:` keywords are listed by the checker's inventory, not raised here, until the registry covers every slot |
| `swap(text, choices, override="")` | `choices`: slot id to a choice id, `None` (empty the slot, only where `omittable`) or absent (keep) | New text and a report per slot (kept, swapped, emptied, missing line). Byte-identical text when nothing is chosen and `override` is blank |
| `render(text, rule, scene)` | Text, the engine's rule as `compose_rules` publishes it (`envFirst`, `fx`; none for Qwen) and the scene name from `scene_naming.scene_of(path, engine_words)` in `tools/naming` (the `_Scene_<Name>` tail of a workflow path, after one trailing engine word; empty otherwise). The generator, the ST Adaptations node and the panel share that one reader | The per-engine rewrites moved from `compose.js` (`enginePrompt`, FireRed's Background sentence). Identity without a rule. Idempotent: rendering twice equals rendering once (tested against the generator's `engine_prompt`) |
| `variant_of(report)` | The swap report | Folder-safe variant: the choice id for one slot; empty when nothing was swapped; several slots wait for Q-095bbee8af3a-1 |
| `load_choices(path)`, `choices_for(catalogue, slot, set)`, `combo_values(...)`, `entry(catalogue, slot, id)` | The published file, a set stamp (blank or unlisted means the whole catalogue) | The choices (id, shown name, group, lines); combo values with `None` first only where omittable; one entry by id from the whole catalogue, so a saved workflow survives a narrowed set |

Rules the contract fixes:

- A choice id that is no longer published, or a chosen slot whose line
  is missing from the prompt, is an error naming the slot and value. It
  is never a silent keep and never an appended line.
- `override` lines (`Label: value`) go through the same keyword parser
  after the choices. They give no variant; the report lists them.
- The node always outputs `render(swap(text))`. With Adaptations off,
  `swap` is a pass-through but `render` still runs, because `compose.js`
  no longer rewrites prompt text.
- Choice text is published resolved. Pose text has no tokens today (all
  92 `data/art/motion` files checked December 31), so the palette-token
  question does not block the pose slice.
- **A pose is three lines (user, December 31).** A motion file writes
  `Body:` (body angle), `Head:` and `Pose:`; a pose choice replaces all
  three. The pose's `Body:` becomes `Stance:` because 0_Edit prompts use
  `Body:` for the physique (test render needed). `Gaze:` and
  `Expression:` stay as they are in 1a; the unlabelled editorial sentence
  and breeze stay and are reported.
- **Missing part lines fold into the primary line (provisional).** A
  prompt with only a `Pose:` line still takes a three-line choice: the
  parts whose own line is absent are joined, as sentences, in front of
  the `Pose:` value. A missing primary line is an error. Revisit after
  test renders.

**Published `st-slot-choices.json`** (deploy writes it next to
`st-engine-choices.json`; a sample is built by
`python tools/prompts/build_slot_choices.py` into
`tools/prompts/samples/`):

```json
{
  "version": 1,
  "slots": {"pose": {"label": "Pose", "group": "Pose", "omittable": false,
    "swappable": true, "primary": "pose", "lines": [
      {"key": "stance", "keyword": "Stance", "legacy": []},
      {"key": "head", "keyword": "Head", "legacy": []},
      {"key": "pose", "keyword": "Pose", "legacy": []}]}},
  "groups": {"pose": [{"id": "action", "label": "Action"}, {"id": "scene/story", "label": "Scene › Story"}, "...",
    {"id": "themes/eastern/ninja", "label": "Eastern › Ninja"},
    {"id": "heroes/drakn-sisters/drakness", "label": "Drakn Sisters › Drakness"}]},
  "choices": {"pose": [
    {"id": "three-quarter-glamour", "name": "Classic 3/4 Glamour Stance",
     "group": "standing", "source": "data/art/motion/standing/three-quarter-glamour.json",
     "lines": {"stance": "...", "head": "...", "pose": "..."}}]},
  "sets": {"sovereign-females": {"pose": ["three-quarter-glamour", "..."]},
           "_base_sets/female": {"pose": ["..."]}}
}
```

`groups.pose` lists the groups in display order as `{id, label}`; the
label is data (the builder title-cases the folders and drops the `heroes/`
or `themes/` kind), so the picker shows it as published. `choices` is the
whole catalogue with the full entries, text published once; a set lists the ids its effective cards reference (its own and its base sets'). Choice lines are keyed by
line key, not keyword. Set keys are the first folder under `_sets`, or
`_base_sets/<folder>` (provisional, to match the nodes' `set` stamp).

**Where poses live (user, December 31).** One shared home,
`data/art/motion/<group>/`, whose folders are the panel groups (action,
dynamic, photo, romantic, scene, standing, walking). A pose stays with
its owner only when it is a theme's (it uses the theme's props, e.g.
`themes/eastern/ninja/motion/`) or a hero's signature
(`heroes/<group>/<hero>/motion/`); those publish as groups named after
the owner. Choice ids are file stems, unique across all motion folders
(the builder fails otherwise). Pose text written inline is not published.

**Body views are poses too (Beacon, January 1).** The `0_Edit` pose texts
come from `data/art/studio/views/body/` (a `description`, used by cards
as `components.view`), the second home the slot table names. The builder
publishes each body view as a choice in the `views/body` group
(`Views › Body`) with only a `pose` line; head views are not poses. Set
lists count each set's effective cards, including those its base sets
add (through the generator's `base_sets` expansion), so a set built on
`human` lists the poses of its base-set cards. A view's `negatives` are
the first negative-prompt line. The catalogue publishes them per choice
(`"negatives"`, the view's list as written), and ST Adaptations swaps that
line with the pose (Q-3747a11e71cd-12, agreed with Harbor January 1; see
the [pose slice findings](../analysis/art-slots/2026-12-30-generator-comfyui-consistency.md#pose-slice-findings-beacon-january-1)).

**Inline poses moved (Beacon, December 31).** Every inline pose now has a
home; the rule is in [data/art/README.md](../../data/art/README.md)
("Every pose has one home"):

| Source | Moved | Home |
| --- | --- | --- |
| `components.pose` text in `_sets` cards | 210 slots, 101 texts (2 matched existing pieces) | shared: `motion/scene/{story,realm,glamour}/`; one hero: `heroes/.../<slug>/motion/<slug>-<scene>` |
| `scene-recipes.json` row poses (behind the `_base_sets` `{row.pose}` cards) | 37 rows (5 matched the realm pieces) | `motion/scene/{duty,quiet,domain,craft}/<section>-<id>` |
| top-level `"pose"` card fields (drakn-bound and Drakneta signature scenes) | 12 cards | `heroes/.../<slug>/motion/<slug>-signature-stance` |

Kept inline: the realm `nightfall` row, whose `{mat}` is filled per
element. The drakn-bound texts were written "He ..."; their pieces use the
library's feminine wording, and the generator's `masculine()` restores
each one exactly. Proof: three full `bin\prompts.cmd` runs with zero
changed files (40,448 art and 956 video prompts). The catalogue grew from
111 poses in 28 groups to 253 in 63; the builder now expands a table
card's `{row.pose}` to its recipe rows, and a test fails if any set
still writes a pose inline. Shared poses sit one folder deeper, so
groups such as `scene/story` appear (Harbor's picker shows them as
`group › name`).

**Pose companions (user, December 31).** A motion file's default gaze
and expression are not applied by a pose choice in 1a; they become their
own slots later. Revisit after test renders.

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

## Wearing slot (Phase 1b pilot, January 1)

The user's direction (January 1, verbatim): "Ok so we can work on the
outfits/wearing next ... and Harbor is helping to finalize and fine tune
the UX side of things - but from a wardrobe I woudn't want a single
workflow, but in types of outfits.  Because even in the poses selection
there are so many and outfits will be more - but I do like how Harbor did
some of his work and allows so many poses to be chosen.  So we'll work on
this as we go, but outfits and wearing is fine to be next."

Evidence (Beacon, read January 1 from the 707 cards in
`_base_sets/female/1_Alpha/4_Outfits`): each outfit folder holds one card
per pose (the base card, `-3qg`, `-3qr`, `-crouch`), and within a type
folder the cards differ only in `view` and the outfit (`wearing`, its
footwear and sheen), except for a few outlier pieces listed below.

1. **One workflow per outfit type.** The type is the folder under
   `4_Outfits` (athletic, backless, bikini, costumes, dresses, gowns,
   lingerie, one-piece, robes, sets, tops). Each type workflow has an
   outfit dropdown and a pose dropdown; ST Queue batches many outfits and
   poses at once, as it does poses. `celestial` (one outfit in six
   poses) collapses its poses only, and `source` (reference variants)
   stays as it is.
2. **The collapse groups by the rest of the prompt**, as the pose
   collapse does: cards whose prompts differ only in the published pose
   and outfit lines (and their negative lines) become one workflow,
   defaulting to the type's first outfit in catalogue order. An outfit
   whose card differs elsewhere forms its own workflow in the type, named
   by the piece that differs: `runway-lean` figure (8 outfits, a
   deliberate pairing), the `clear-props-for-outfit` edit task (16
   outfits, which lack the "replace the incoming outfit" sentence; this
   looks like drift, and unifying it is a user decision because it
   changes renders) and the blowing-kiss expression (1 outfit).
3. **An outfit choice is a wardrobe piece, as a pose choice is a motion
   file.** The outfit folders name the same wardrobe piece twice in 7
   places (`triangle-bikini` and `multicolor-triangle-bikini`, for
   example) and
   the `source` folders point at keep-outfit policies, so the folder is
   not a stable identity. The Wearing catalogue lists every `kind:
   wearing` piece under `data/art/wardrobe` (299, grouped by folder, such
   as `swimwear/bikini`); its id is the file name, qualified by its
   folder where two folders share a name
   (`athletic-leggings-and-crop-top`, `sets-leggings-and-crop-top`, as
   the base set already names them). Its `Wearing:` line is the piece as
   the generator resolves it, with the nested `{{SHEEN}}` expanded from
   the piece the outfit cards most often pair it with, so the text
   matches today's prompts. Colour tokens stay (see
   5). Choices carry their negatives.
4. **Footwear is its own slot, defaulting from Wearing** (decision 8).
   A Wearing choice names its footwear (`defaults.footwear`: the
   `legs_feet` piece its outfit cards use most; 265 of 299 have one), and
   the Footwear catalogue lists every `legs_feet` piece (58), grouped by
   `wardrobe/footwear` folder. The registry marks the slot
   `defaultFrom: wearing`. Rule for the node: a slot left on `Use
   current` follows the default of a swapped slot it defaults from, so a
   new outfit brings its own shoes; an explicit Footwear pick wins.
   Expression and Gaze defaulting from Pose reuse the same rule. Shoes
   live only on the `Footwear:` line: the 24 swimwear pieces (athletic,
   backless, bikini, lingerie, one-piece and the skin-tone base layer)
   no longer end with `{{FOOTWEAR}}`, and the Alpha pose, Bare Neutral
   and Layers templates carry their own `?Footwear: {{FOOTWEAR}}.` line,
   so a Footwear swap never leaves old shoes in the Wearing text.
5. **Colour tokens are filled per workflow** (decision 3). Choice text
   keeps `{{PRIMARY}}`, `{{ACCENT_SOFT}}`, `{{METAL}}` and `{{MAGIC}}`,
   because the catalogue is shared by every hero. The generator stamps
   each V3 workflow with its hero's values for those tokens, and ST
   Adaptations fills them after a swap. A token without a value is an
   error, never left in the prompt.
6. **Negatives:** the Wearing and Footwear negative lines are not the
   first line of the negative prompt, so the node finds a slot's line by
   matching the current choice's negative text, not by position.
7. **Set lists:** a set offers the wardrobe pieces its effective cards
   use (`wearing` for Wearing; `legs_feet` and `footwear` for Footwear),
   as for poses. Directory pointers such as `data/art/wardrobe/dresses`
   come later.
8. **Groups:** the registry lists the panel groups in tab order (Pose,
   Wardrobe, Scene, Camera, Look, Figure) and each slot names its group
   by id; the catalogue publishes a slot's group as `{id, label}`. One ST
   Adaptations node serves one group, and a stage's template decides
   which groups it shows by the slot lines it holds. Wearing and Footwear
   are in the catalogue now (built by `tools/prompts/build_slot_choices.py`);
   they stay inert in the node until Harbor adds their widgets.

**Implemented (January 2, Beacon; `tools/workflows/v3_workflows.py`).**
The user approved Qwen21 for the V3 outfit workflows ("If the question
is for Qwen21 as the engine, then yes"), so `qwen21` covers the `edit`
and `alpha` phases. `make --version V3` now:

- groups by the outfit-type folder, the picked slots and the rest of the
  workflow, with the picked lines blanked and every choice negative term
  removed from the negative prompt (for the grouping key only);
- picks the default by type catalogue order for Wearing, then the pose
  the set uses most, then the footwear the Wearing names;
- names a group in one folder by its members' common words, a type group
  `<Type>.json`, a type outlier `<Type>_<Label>.json` by the first labelled
  line that differs from the type's main group (`Gowns_Body`,
  `Bikini_Body`: the runway figure; `Source_Hair`), and re-posed copies
  beside a pose-keeping base `<Name>_Pose.json` (`3_Footwear/heels/Heels_Pose.json`);
- stamps `extra.st_tokens` with the hero's values for the colour tokens
  the wardrobe text embeds (`ACCENT_SOFT`, `GEM`, `MAGIC`, `METAL`,
  `PRIMARY`, `SKIN`), as `gen_prompt` resolves them.

The `clear-props-for-outfit` cards are the reference variants (halter,
gown, silk and `source`); their Wearing is not a catalogue piece, so each
collapses over pose only in its own folder. Caveat for the node: the
generator drops a negative term from a later line once an earlier line
holds it, so the default's Pose line can hold a term (A-pose's "cropped
feet") that other poses leave to the generic line; after a swap the node
should keep a term the old choice removed from the generic line when the
new choice does not carry it.

Harbor owns the node and panel side (the defaults rule, the colour-token
fill, negative matching and the outfit picker); the contract is agreed
in the [collab thread](../collab/2026-12-22-harbor-beacon-sync/README.md).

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
