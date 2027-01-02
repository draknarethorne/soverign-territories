# Generator, data/art and ComfyUI consistency (December 30)

Status: analysis, with the user's decisions so far. Nothing in `data/art`,
the templates, the generator or the ST nodes was changed. Evidence was read
by Beacon on 2026-12-30 on `work/art-base-sets-phase-1a` from `data/art`,
`data/art/_templates`, `tools/generators/gen_prompt.py`, the ST node code and
the rendered prompts in `prompts/` (41,524 files).

The work is tracked as PV7 to PV9 in the
[V2 prompts prototype plan](../../plans/2026-12-22-art-workflow-v2-prompts-prototype.md#generator-and-comfyui-consistency-december-30-beacon).
Once the analysis is complete, the agreed rules move into a design
document; until then, the decisions recorded here are direction, not final
design. Work proceeds in small chunks and adapts as testing shows how the
prompts render.

## Goal

Support both (a) pre-generated workflows with every tag expanded, which run
with ComfyUI's own Run, and (b) pre-generated workflows where chosen slots
(Pose, Expression, Wearing, Footwear, Background, Lighting and others) can
be swapped in the ST client from curated choice lists published from
`_set`, `_base_set` or `data/art` directories. The generator, `data/art`
and the ST nodes must share one vocabulary for slots, labels, choices and
naming.

## Open questions

- **Labels for related lines (user, December 30, needs more thought).**
  `Hair:` and `Eyes:` are each used for two different things today (see
  [further audits](#further-audits-beacon-december-30) item 2). The user
  prefers a small, consistent set over many unique labels: keep the
  standard `Hair:` and `Eyes:` and add extended forms such as
  `Hair <qualifier>:` and `Eyes <qualifier>:` for styling or effects.
  The qualifier list and the Qwen21 behaviour are still to be worked out.

## Discovery pass


A read-only discovery pass compared the generator, `data/art`, the ST
nodes and panels, and the earlier V2 design. It was run at `d444756cab`.
Nothing was changed. The user's answers follow the findings.

## Findings

- **Pose variants multiply workflows.** `female/1_Alpha/4_Outfits` holds
  707 workflows: 174 primary, 174 `-3qg`, 173 `-3qr`, 173 `-crouch` and
  13 `-a`. They wear 163 distinct `components.wearing` values. Leaving
  out `wearing`, `view`, `legs_feet` and `pose`, the 707 files reduce to 10
  distinct recipes, and one recipe covers 516 of them. Four
  `studio/views/body` pieces account for 695 of the views.
- **There is no published pose list.** The `_base_sets/<base>/poses.json`
  catalogue in the [authoring reference](../../design/art-base-sets-authoring.md)
  exists only in the prototype (the BS1 target). Production cards are
  expanded files, and nothing publishes pose choices to ComfyUI.
- **"Pose" spans two slots.** Cards use `view` (905 uses) and `pose`
  (988 uses). Verified against the templates and the rendered prompts in
  `prompts/` (December 30):
  - `Pose: {{VIEW}}` is labelled in `alpha-reference`, `edit-cleanup`,
    `edit-reference`, `prime-outfit-reference` and
    `outfit-replace-reference`. It is an optional `?Pose: {{VIEW}}` line in
    `bare-*` and `footwear-preserve-reference`.
  - `{{VIEW}}` sits on its own line in `pose-female/male-human`,
    `head-human`, `head-direction-reference` and `pose-view-human`. The
    view text supplies its own lead-in; for example, Angelica's Prime
    renders `Standing A-pose: upright, feet apart, ...`.
  - `Pose: {{POSE}}` is labelled in `motion-*` and
    `scene-replace-reference`. `{{POSE}}` is bare text in the showcase
    and other scene templates.
  - A rendered scene pose can carry gaze and expression; for example,
    Angelica's `Replace_Scene_Glamour` includes "eyes to camera. alluring,
    confident; lips slightly parted". That bears on the Pose and
    Expression boundary.
  - `Figure:` is not a pose. `Figure: {{FIGURE}}` appears only in
    `pose-female/male-human` and two `experiments` templates.
    `tokens_for` in `gen_prompt.py` joins the character's physique fields
    in a fixed order, plus any distinguishing marks:
    - female: build, torso, bust, arms, hips, legs;
    - male: build, chest, arms, waist, legs.

    Fields promoted to the Critical details block are left out. Hair has
    its own `Hair:` line. Rendered lines carry whatever those curated
    fields hold, for example limbs, hands and pelvic-area shading. A scan
    of every rendered `Figure:` line in `prompts/` (1,826 lines) found no
    pose, gesture or expression. The only stance wording is in Sandalyn's
    curated legs text, which ends "and a steady stance". It renders in all
    four of her `Bare_Base` prompts: the primary, `3QG`, `3QR` and
    `Crouch`. It is left as is for the user to judge.
- **Labels drift per slot.**
  - `{{BACKGROUND}}` is labelled `Background:`, `Environment:` (scenes),
    `Studio backdrop:`, `Location:` (showcase), `Background and
    lighting:` (reference edits) or `Lair:` (dragons).
  - `{{WEARING}}` is labelled `Wearing:`, `Wearing` without a colon
    (wardrobe, showcase and scenes) or `Clothing:`, or sits inline in
    `Result: she is wearing {{WEARING}}` (`bare-*`).
  - The generator has no slot-to-label table: labels are template text, and
    `gen_prompt.py` maps component keys to `{{TOKENS}}` (`SLOT_DEFAULTS`,
    the `legs_feet` to `footwear` remap).
  - Per the user, unlabelled tags and label variants come partly from
    drift and quick one-off fixes, between older and newer templates. The
    templates and art were tuned for plain Qwen. Which form works best
    with Qwen21, the new standard, is untested, and some template and art
    adjustments are already known to be needed.
- **Combined tags may resist swapping.** A single `{{TAG}}` can join
  several items, so swapping one choice can also replace or drop others.
  The [combined-tag survey](#combined-tags-survey-december-30-beacon)
  below covers every combining mechanism in the generator.
- **Engines already have one home.** `workflows/workspaces.json` feeds
  `source_naming.engine_registry()`, the generated `web/engines.js` and
  `st-engine-choices.json`. The Python node reads `engines.js`.
- **Hard-coded duplicates remain:**
  - Filename presets and tokens in `filename_node/naming.py`,
    `v2_workflows.py` and `web/compose.js`.
  - Stage words in `STAGE_WORDS` (`comfy_workflows.py`) and
    `art_layout.py`, alongside `_schema/stages.json`.
  - Loader and saver node-type lists in both `naming.py` and `compose.js`.
- **The prefix rule exists in three implementations:**
  - The generator: `prompt_index` and `source_naming`, written by
    `patch_wf`.
  - Client composition: `enginePrefix`.
  - The node: `resolve_prefix` and `build_prefix`.

  SC13 in the [ST tools plan](../../plans/2026-12-30-st-comfyui-tools.md) is
  converging them.
- **Nothing is swappable at runtime yet.** The panels swap engines and
  the prefix, never prompt lines. The generator bakes every slot into the
  prompt text and exports no choice lists.

## Combined-tags survey (December 30, Beacon)

This survey covers every place where `gen_prompt.py` joins several items
into one token. Each mechanism was traced in the code, then counted across
the 2,176 cards that have components, with each piece resolved by the
generator's own `load_piece`. The rendered results were checked in
`prompts/`. Only one template line holds two slot tokens:
`card-art.txt` puts `{{FRAMING}}` and `{{BACKGROUND}}` together. Apart from
that, the combining happens inside tokens, not on template lines.

1. **A multi-field piece is joined into its slot.**
   `resolve_components_tokens` joins all of a piece's content fields
   with spaces, so each slot gets exactly one token. Today this affects
   only motion pieces in the `pose` slot: 44 motions across 516 cards. The
   joined fields, in order, are editorial, breeze, body, head, gaze,
   expression, pose and extras.
   - The same data is already expanded in another template.
     `motion-human.txt` loads the motion as a whole `component` and
     renders it as `Body:`, `Head:`, `Gaze:`, `Expression:` and `Pose:`
     lines, with editorial and breeze on lines of their own.
   - Angelica's `Motion_Arching_Twist` prompt shows those labelled lines.
     Her `Replace_Scene_Glamour` prompt shows one 80-word `Pose:` line
     that also carries the editorial style, "Light breeze", the gaze and
     the expression.
   - Partial swapping exists already. The fields marked `overridable` in
     `_schema/field-vocabulary.json` (gaze and expression) are replaced
     inside the joined text when a card sets `components.gaze` or
     `components.expression`. A value starting with `+` extends the
     default instead.
2. **Character fields are joined.** `tokens_for` builds these tokens:
   - `{{FIGURE}}` and `{{FIGURE_FRAME}}`: the physique fields. Cards use
     them as a literal `body` value 716 times.
   - `{{HAIR}}`: the hair colour plus a highlights piece.
   - The hair line: hairstyle plus the hair piece's breeze.
   - `{{FACE_STYLE}}`: eyeshadow, blush and brows from one phrase.
   - `{{KEY_BLOCK}}`: already one labelled line per detail.

   These are identity, not runtime choices. The exceptions are the
   hairstyle, makeup, and the standard figure profile (`figureProfile`).
3. **Set pieces are joined.** A piece with `includes` joins the
   descriptions of the pieces it lists with "; ". This appears in 17
   jewelry cards and 15 wearing cards. A set is one choice, so this is
   probably fine as a unit.
4. **Tokens nest inside piece text** (one slot depends on another).
   - `wearing` contains `{{FOOTWEAR}}` (101 cards) and `{{SHEEN}}` (27).
   - `underlayer` contains `{{FOOTWEAR}}` (46) and `{{SHEEN}}` (16).
   - `body` contains `{{FIGURE_FRAME}}` (673) or `{{FIGURE}}` (43).
   - `hair_policy` contains `{{HAIRSTYLE}}`, and literal `key_block`
     values contain `{{HAIR}}`.

   Swapping footwear therefore re-renders text inside Wearing.
5. **Character palette tokens sit inside choices.** Wardrobe, jewelry,
   headwear and props carry `{{PRIMARY}}` (1,581 wearing uses),
   `{{METAL}}`, `{{ACCENT_SOFT}}`, `{{GEM}}` and `{{MAGIC}}`. Makeup
   carries `{{LIP}}`, `{{EYESHADOW}}` and `{{LASH}}`. So a pre-rendered
   outfit fragment is specific to one character, unless the client fills
   in the palette.
6. **Pose wording sits in other slots.**
   - 28 literal `effects` values in the backstage scenes carry pose, gaze
     or expression. One example: "laughing over the shoulder toward the
     camera".
   - Fixed template text sets a gaze too: the `Eyes:` line in
     `pose-*-human` says "looking straight at the camera".
   - View pieces set the head turn and the feet: `three-quarter-studio`
     includes "feet balanced for the selected footwear".
7. **Legacy aliases are remapped by code.**
   - `legs_feet` becomes `{{FOOTWEAR}}` when the template has no
     `{{LEGS_FEET}}` token.
   - `clothing` and `clothing_policy` become `{{WEARING}}`.
   - `makeup` becomes `{{MAKEUP_LINE}}` and `{{FACE_STYLE}}`.

**Proposed resolution path (user idea, December 30): expand, don't
concatenate.** This is a proposal for PV7, not a decision.
- The generator renders each field of a piece on its own labelled line,
  as `motion-human.txt` already does, instead of one joined string. Each
  labelled line then becomes one swap span, and the fields become
  candidate choices.
- Scenes would render a motion as Body, Head, Gaze, Expression and Pose
  lines. Pose and Expression then swap without conflict, and the existing
  override registry stays the merge rule.
- `Figure:` could be expanded the same way, into build, torso, bust,
  arms, hips and legs lines. Whether those lines are ever swappable, or
  are only split for clarity and Qwen21 tuning, is a user question.
- Nested and palette tokens (items 4 and 5) need a rule. Either the
  client fills them from a published per-character token map, or each
  character gets its own fragment lists.
- Pose wording in other slots (item 6) needs curated data or template
  edits by the user.

Every change of label or line split is tested on Qwen21 before it
becomes the standard.

**Combined-tag decisions (user, December 30):**
1. **Motion in scenes:** render a motion as `Body:`, `Head:`, `Gaze:`,
   `Expression:` and `Pose:` lines, as `motion-human.txt` does, with
   editorial and breeze on their own lines. This is the more standard
   approach. Test it first, so that it does not complicate a scene's
   underlying art.
2. **Figure:** split it into the standard tags that already exist. Some
   of the resulting lines will be swappable; which ones is decided as the
   work proceeds.
3. **Colour and nested tokens:** choice fragments keep `{{PRIMARY}}`,
   `{{METAL}}`, `{{FOOTWEAR}}` and similar tokens. Each workflow carries
   its character's token map, and the client fills the tokens after a
   swap.
4. **Pose wording in other slots:** Beacon proposes moving that wording
   into the pose, expression and gaze slots, for user review. This covers
   the 28 backstage `effects` values and the fixed gaze lines in
   templates.

**Option raised by the user: unwind the concatenation.** Fix every
template and the `data/art` usage so that each tag is used in one
consistent way.
- It would simplify the generator and the list of tags, but it is a
  larger task and may expose other gaps.
- The joined strings existed as a shortcut, so older templates kept
  working without template changes.
- Do it where a swappable tag needs it.

Beacon recommends unwinding one slot at a time, when that slot becomes
swappable (poses first, then wardrobe). Each step is compared with the
rendered output from before, and the joining code for that slot is
retired once no template needs it. Unwinding everything at once is
reconsidered only if this per-slot approach stalls.

## Decisions (user, December 30, afternoon)

1. **Swap mechanism: pre-rendered fragments.**
   - The generator publishes a choices JSON with text already rendered by
     the one assembler for each choice.
   - The prompt marks each swappable slot's span. ST Queue and Queue
     Folder replace the span.
   - A deployed workflow stays fully runnable with ComfyUI's own Run, using
     the choices it was generated with. The ST tools only offer overrides.
   - Workflows that differ only in a swappable slot collapse into one.
2. **Simple, separate choices.**
   - Pose and Expression are separate dropdowns that must not conflict.
   - Templates need one naming standard per slot. Some templates merge
     pose and expression today, on purpose or by drift. The standard and
     the pose/view boundary are still open (PV7).
3. **One spelling per label.** Every swappable slot has a labelled line
   with one label spelling.
4. **Choice sources:** all three kinds are needed:
   - explicit lists in a `_set` or `_base_set`;
   - directory pointers, such as `data/art/wardrobe/dresses`, with
     optional filters;
   - catalogues such as `poses.json`.

   The amount of `data/art` offered stays curated and simple to declare.
   For example, the female base set offers dresses and gowns, and a `_set`
   adds bikinis. Simple global items (expressions, motions) may always be
   available from the catalogue.
5. **Naming:** a chosen pose becomes `{variant}`; the other path parts
   come from the prefix node. Revisit this after SC13 settles.
6. **Order:**
   - Poses first, then wardrobes and the other blown-out lower stages.
     Background and environment come after those.
   - Curated workflows stay pre-generated with their choices built in
     (scenes, character-specific wardrobes and signature outfits), but
     still allow overrides.
   - For now every swappable slot is open in every pre-generated workflow.
     Protecting a slot is an open topic
     ([AT29](../../plans/2026-12-10-art-open-topics.md#branch-close-transfers-december-30)).
7. **Outfit and pose are separate choices in one workflow** (December 30,
   evening). The view is part of the pre-wired pose, not an outfit × view
   product, so the per-view `4_Outfits` copies (such as `-3qg`) collapse
   into one workflow with an outfit dropdown and a pose dropdown.
8. **Footwear:** the outfit sets the default footwear, and a separate
   Footwear dropdown can override it.
9. **Wardrobe folders get tidied** so that a directory pointer yields
   clean choice lists.
10. **Body overrides** (bust and other figure items) are fixed for named
    characters, whose main `.json` defines them. Generic test subjects
    (Female, Male, Sarazin, Nizaras) should be more flexible, because they
    test incoming characters.
11. **Gaze is a swappable dropdown.** The fixed gaze lines in templates
    are removed in favour of the Gaze slot.
12. **Pilot:** whichever of outfits or poses is simpler and proves the
    dropdown and swap path. Beacon recommends outfits (see below).

**Pilot evidence (Beacon, read on December 30 from
`alpha-outfit-athletic-leggings-and-crop-top-3qg.json`,
`alpha-reference-human.txt` and
`wardrobe/swimwear/athletic/leggings-and-crop-top.json`):**

- Outfits are the simpler pilot. `Wearing:` and `Footwear:` are already
  their own labelled lines, filled by one piece each with no joining.
  Poses touch `Pose: {{VIEW}}`, `Gesture:`, `Gaze:` and `Expression:`,
  plus the motion joins and fixed gaze lines.
- Each choice needs a negative fragment as well. The template has
  `{{WEARING_NEG}}` and `{{LEGS_FEET_NEG}}` spans that must swap with the
  positive text.
- Optional lines (`?Wearing:`) disappear when empty, so a span marker
  must survive an empty choice.
- The wearing text embeds footwear ("matching flat trainers") while
  `legs_feet` picks canvas sneakers. A Footwear override would conflict,
  so footwear wording in wearing pieces is another leak to move (like
  survey item 6).
- The piece sits under `wardrobe/swimwear/athletic` and declares
  `compatibleStages: ["pose"]`, yet an alpha card uses it. Folder tidying
  and any stage filter on choice lists need to agree.
- The wearing text carries palette tokens (`{{PRIMARY}}`, `{{METAL}}`),
  so the client's token map is needed even in the pilot.

**Later answers (December 30, evening):** negatives stay general (no
per-choice negative fragments; slot-specific negatives get reviewed and
trimmed instead); choice lists do not filter by `compatibleStages`; the
pilot is Female `1_Alpha/4_Outfits` only; footwear waits for this audit.

## Footwear audit (Beacon, December 30)

Scanned every `data/art` piece,
2,931 `_base_sets`/`_sets` cards, the hero templates and 41,524 rendered
prompts:

| Finding | Evidence |
| --- | --- |
| Footwear pieces | 84 under `wardrobe/footwear` (`kind: legs_feet`); 129 `legs_feet` pieces in all |
| Wearing pieces that name footwear in their own text | 44 of 595 (for example "matching flat trainers", "matching open-toed high heels", "breeches tucked into the boots") |
| Wearing pieces that nest `{{FOOTWEAR}}` | 25 (101 cards); one also names heels and bare feet |
| Cards with wearing that names footwear **and** a separate `legs_feet` | 63 cards, 18 wearing pieces; the leggings card renders "matching flat trainers" and "Footwear: … canvas sneakers" |
| Cards with wearing but no `legs_feet` | 487; footwear comes only from the wearing text, or is absent |
| Rendered `Wearing` lines naming footwear | about 5,800 prompts ("bare feet" 3,574, heels 667, sandals 529, shoes 447, sneakers 276) |
| Footwear label spellings | `Footwear:`, `Legs & feet:` and `Legs and feet:`; tokens `{{LEGS_FEET}}` and `{{FOOTWEAR}}` |
| Wearing label spellings | `Wearing:`, `Wearing` (no colon), `Clothing:`, and `Result: she is wearing` |
| Pose wording in a footwear piece | `wardrobe/footwear/barefoot/barefoot-a-pose.json` ("planted flat on the floor, slightly apart with the toes pointing the same way as the hips"); 20 cards, 325 rendered prompts |
| Templates without a footwear line | `scene-minimal-human.txt` relies on the wearing text |

Beacon's recommendation, for user review:

1. Footwear lives only in its own slot: one label (`Footwear:`) and one
   token (`{{FOOTWEAR}}`, with `LEGS_FEET` kept as an alias until the
   templates are converted).
2. Each wearing piece may declare a default footwear piece. The generator
   fills `Footwear:` from the card, then from the outfit's default; the
   client's Footwear dropdown overrides it. This is the agreed "outfit
   default plus override".
3. Remove footwear words from the 44 wearing pieces and the `{{FOOTWEAR}}`
   nesting from the 25. Where the outfit names its footwear ("matching
   flat trainers"), move it into an existing or new footwear piece and set
   that piece as the outfit's default.
4. Garment text that only refers to footwear ("tucked into the boots") is
   a coupling question for the user, not an automatic strip.
5. Move the stance wording out of `barefoot-a-pose` into the pose (view)
   slot, and leave a plain bare-feet piece.
6. Settle the `Wearing:` and `Footwear:` labels for every template as part
   of PV7, and check them on Qwen21 before adopting them.

**Footwear decisions (user, December 30, evening):**

- The recommendation is approved, together with fixing tag drift while
  standardising: templates often lacked a tag, so its content was pushed
  into other `data/art` pieces to make them work.
- Footwear describes only the footwear. Foot placement belongs to the pose
  tags. A separate Legs slot can be added if needed.
- Garment text that refers to footwear is reworded neutrally (for example
  "breeches tucked into the footwear"), so any footwear choice fits.
- Labels: `Footwear:` and `Wearing:` everywhere, checked on Qwen21 first.

## Pose, view, gaze and expression audit (Beacon, December 30)

Same
sources as the footwear audit. Noise such as "sultry" hair, "standing
stones" and "lean legs" was checked by hand and excluded.

| Finding | Evidence |
| --- | --- |
| Pieces | 49 `view` (34 body, 9 head, and 6 in `studio/gesture` that are mislabelled `kind: view`), 103 `motion` (46 generic, 57 theme), 8 `pose`, 7 `gaze`, 67 `expression` (33 generic, 19 theme, 15 hero) |
| Card slot use | 905 cards use `view` (702 with a `gaze`), 988 use `pose` (300 with an `expression`); `gesture` appears once |
| Two template families | Alpha, edit and study templates use `{{VIEW}}`; wardrobe, scene and motion templates use `{{POSE}}` |
| Label drift | `Pose: {{VIEW}}` (9), bare `{{VIEW}}` (5), `Pose: {{POSE}}` (3), bare `{{POSE}}` (9), `Expression:` with and without a full stop |
| Missing slots | Only 4 templates have a `Gaze:` line and 10 an `Expression:` line; wardrobe and scene templates have neither, so gaze and expression ride inside the motion text that fills `{{POSE}}` |
| Motions embed defaults | Motion pieces carry `defaultGaze` and `defaultExpression` and join them into one `Pose:` string (combined-tags survey item 1) |
| View pieces carry a pseudo-label and an edit instruction | `standing-a-pose-legacy-female.json` starts "Standing A-pose:" and ends "(replace the source photo's pose, head tilt and body angle entirely)"; 1,456 rendered lines |
| Static pose text in templates | `pose-view-human.txt` ("Standing A-pose, the same stance as the incoming image…", 345 prompts) and `alpha-reference-human.txt`'s variant line combine fixed pose text with `{{VIEW}}` |
| Fixed gaze | `pose-female-human.txt`, `pose-male-human.txt` and two experiments fix "looking straight at the camera" in an `Eyes:` line |
| Stance inside wearing | `barefoot-a-pose` nested through `{{FOOTWEAR}}` puts "bare feet planted flat on the floor…" into 973 `Wearing:` lines |
| Pose-coupled pieces in other slots | `edits/deluxe/outfit-seated*.json` and `outfit-reclining.json` ("for the selected seated pose", 138 prompts); `studio/shots/seated-three-quarter.json` ("framed from the knees up while she sits", 184 prompts, also female-only wording) |
| Scene beat lines | Curated scene lines carry gaze, expression and pose together ("glancing back with an excited smile…"); the 28 backstage `effects` literals are the same pattern |

Beacon's recommendation, for user review:

1. Use one rule for every slot: **a piece may declare defaults for
   other slots, but never embeds their text.** A motion declares its
   default gaze and expression the way an outfit declares its default
   footwear. The generator renders each one on its own labelled line, and
   the client can override each.
2. Every pose-family template gets `Pose:`, `Gaze:` and `Expression:`
   lines. Each needs a Qwen21 check before the change is adopted.
3. View pieces drop their "Standing A-pose:" pseudo-label. The "replace
   the source photo's pose" instruction moves into the edit task.
   Templates drop static pose text and the fixed "looking straight at the
   camera" line in favour of the Pose and Gaze slots.
4. Fix the 6 gesture pieces to `kind: gesture`.
5. Reword pose-coupled pieces neutrally, for example "for the selected
   pose" and a framing without "while she sits". Where wording must match
   a pose, the piece locks that pose.
6. Curated scene beat lines stay as written and lock their pose, gaze
   and expression slots. This joins the protected-slots open topic
   ([AT29](../../plans/2026-12-10-art-open-topics.md#branch-close-transfers-december-30)).

**Template slot rule (user, December 30, evening):** optional `?` lines
now exist, which they did not when content was pushed into other
`data/art` pieces. So every template can always carry each standard slot
line (for example `?Footwear:`). When neither the card nor the GUI
supplies a value, the line renders nothing and the model follows the
incoming image. This makes it easy to see what each template can accept.
Beacon's next audits: a template slot-coverage matrix (which standard
slot lines each template has) and the `Figure:` contents and drift.

**Pose-family decisions (user, December 30, evening):**

- The "defaults, never embedded text" rule is approved, with **default
  coupling** as its core: a motion references a default expression (and
  gaze), so picking that motion brings them along; an outfit references a
  default footwear (a swimsuit defaults to heels, bare feet or flip-flops
  by type). Every coupled value still renders on its own standard line,
  and the `data/art` card or the GUI can override it.
- When `data/art` is re-evaluated, outfits with no footwear today get a
  default footwear reference where one makes sense.
- One Pose dropdown: studio views and motions are both choices, with the
  list curated per workflow.
- Curated scene beat lines stay as written and lock their slots.

## Further audits (Beacon, December 30)

Sources: 38 hero templates, 41,524 rendered prompts and `gen_prompt.py`.

1. **Template slot coverage.** The 38 hero templates use about 90 distinct
   tokens. Standard slots are missing unevenly: wardrobe and scene
   templates have no `Gaze`, `Expression`, `Lighting` or `Camera` line,
   and 6 templates (`hair-preserve`, `layer-preserve`, `final`, `polish`,
   `firered-prime-face-lock`, `hair-human`) have almost no slot lines.
   Unlabelled slot tokens: `{{PHOTO_STYLE}}` (11), `{{EFFECTS}}` (8),
   `{{MAKEUP_LINE}}` (7, which carries its own `Makeup:` label),
   `{{FACE_STYLE}}` (4), bare `{{POSE}}`/`{{VIEW}}` (16) and
   `Wearing {{WEARING}}` without a colon (10). Proposal: one canonical
   template skeleton listing every standard slot as an optional `?Label:`
   line, so what a template accepts can be read at a glance.
2. **Reused labels for different slots.** `Hair:` is used for the key-detail
   hair colour and again for the hairstyle (17,705 prompts). `Eyes:` is
   used for the key-detail iris colour and again for the gaze line or the
   eye effect (33,315 prompts). A swappable slot needs a unique label, for
   example `Hair colour:` and `Hairstyle:`, or `Eye colour:`, `Gaze:` and
   `Eye effect:`. Each needs a Qwen21 check.
3. **Figure.** `tokens_for` builds `FIGURE` from the physique fields, minus
   any field promoted to the critical-details block (`keyDetails`), so its
   content varies per card. `FIGURE_FRAME` also drops the bust. The field
   list is chosen by whether the physique has a `bust` field, not by an
   explicit sex. Rendered as `Figure:` in 1,826 prompts and as `Body:` in
   20,150 (the `body` slot is `{{FIGURE_FRAME}}` or `{{FIGURE}}`). Bust
   appears as a key-detail line, a `Bust:` slot and, in scenes, inside a
   "Fit the outfit closely to the body…" paragraph that re-describes bust
   shaping. Proposal: render each physique field on its own standard line
   (as agreed for Figure), keyed by an explicit field list rather than
   the bust test, with one rule for key-detail promotion.
4. **Background family.** Eight labels: `Background` (34,494 lines),
   `Setting` (4,873), `Environment` (3,579), `Location` (1,299), `Scene`
   and `World` (956 each), `Background and lighting` (862) and `Studio
   backdrop` (534). Scenes use pairs: `Environment` + `Setting`,
   `Location` + `Setting`, `Scene` + `World`. One line is the place; the
   other is the world or realm style. Proposal: two standard slots,
   `Background:` (the place) and `Setting:` (the world style), with
   `Lighting:` kept separate. This retires `Background and lighting`.
5. **Hair and face joins.** `HAIR_ESTABLISH`, `ALPHA_HAIR` and
   `HAIR_POLICY` combine colour, highlights, style and breeze, plus
   "(fully replace the source photo's hairstyle)". `MAKEUP_LINE` and
   `FACE_STYLE` are prebuilt lines that include their own label.
   Proposal: hairstyle, breeze and makeup become their own labelled
   slots, and the replace-the-source instructions move to the edit task.
6. **Conditional prose.** The `ALPHA_*` tokens are sentences chosen by
   whether a view, background or lighting was set (for example "adopt the
   selected pose" versus "preserve the incoming pose"). If the client
   swaps a value into a slot that was empty when the workflow was
   generated, these sentences contradict it. Rule: a swappable slot must
   be filled at generation time (a default), or the dependent sentence
   must render client-side.
7. **Palette tokens.** Pieces embed `{{PRIMARY}}` (671 pieces), `METAL`
   (557), `ACCENT_SOFT` (391), `MAGIC` (205) and `GEM` (166), plus lip,
   eye-shadow, lash, blush and brow tokens. Missing hero values fall back
   to values derived from the accent colour. The client token map must
   carry the resolved values, fallbacks included, and the one-level
   nesting (`{{FOOTWEAR}}` inside wearing, `{{PRIMARY}}` inside footwear).
   Card-level string fields also become tokens automatically, through the
   loop over card keys in `gen_prompt.py`.

**Further decisions (user, December 30, late evening):**

- Background family: two standard slots, `Background:` (the place) and
  `Setting:` (the world or realm style), with `Lighting:` separate.
- Conditional prose: every swappable slot gets a default when the
  workflow is generated, so the generator's dependent sentences stay
  correct.
- Figure: the physique field list comes from an explicit sex or
  body-type field on the hero, not from the presence of a bust field.
- Labels for related lines remain open (see [open questions](#open-questions)).
- Next: draft the canonical template skeleton and the PV7 slot table.

## Label inventory (Beacon, December 30)

Every `Label: {{TOKEN}}` line in the prompt part of the 38 hero templates
(file counts in brackets):

- One slot, several labels:
  - `BACKGROUND` uses Background (20), Environment (7), Background and
    lighting (2), Location (2) and Studio backdrop (1).
  - `WEARING` uses Wearing (4), Clothing (2) and Result (4).
  - `LEGS_FEET` uses Legs & feet (9), Footwear (3) and Legs and feet (2).
  - `FIGURE` uses Body (4) and Figure (4).
  - `FRAMING` uses Framing (2) and Shot (2).
- One label, several slots:
  - `Pose:` holds `VIEW` (11) or `POSE` (3).
  - `Eyes:` holds `EYE_COLOR_PART` (3), `LASH` (4), `EYE_DETAIL` (2) or
    `EYE` (1).
  - `Skin:` holds `SKIN`, `SKIN_EDIT` or `SKIN_LINE`.
  - `Hair:` holds `ALPHA_HAIR` or `HAIR_POLICY`.
  - `Body:` holds `BODY`, `FIGURE` or `ALPHA_BODY_KEEP`, and `Physique:`
    holds `BODY_POLICY`.
- Unlabelled tokens on their own line: `KEY_BLOCK` (26), `KEEP_LINE` (17),
  `PHOTO_STYLE` (11), `BODY_CONTOUR` (10), `POSE` (9), `REALM` (9),
  `EFFECTS` (8), `EYE_EFFECT` (8), `MAKEUP_LINE` (7), `VIEW` (7), `STRIP`
  (5), `BREEZE` (4) and `EXTRAS` (4). The `CUSTOM_*` tokens appear once
  each.

## Proposal: template skeleton and slot table (Beacon, December 30)

A proposal for review, not a decision. Every hero template would draw its
prompt lines from one skeleton. A template keeps the lines it needs and
leaves out none of the swappable slots: each one is an optional `?` line,
so an empty value renders nothing, and the generator always fills a
default (see the decisions above). Fixed instructions (the task, preserve
and result sentences) stay template text around the slots. The order
below follows today's most common order (task, subject, wardrobe, pose,
scene, camera, result); whether order matters on Qwen21 needs a test.

```text
{{EDIT_TASK}}                      fixed task sentence (template text)
?Likeness: {{LIKENESS}}
?{{KEY_BLOCK}}                     key-detail block, generator-built
?Body: {{BODY}}                    one line per physique field (see table)
?Skin: {{SKIN}}
?Hair: {{HAIRSTYLE}}
?Hair color: {{HAIR_COLOR}}
?Eyes: {{EYE_COLOR}}
?Makeup: {{MAKEUP}}
?Wearing: {{WEARING}}
?Headwear: {{HEADWEAR}}
?Jewelry: {{JEWELRY}}
?Arms: {{ARMS}}
?Back: {{BACK}}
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
?Eyes effect: {{EYE_EFFECT}}
?Companion: {{COMPANION}}
?Style: {{PHOTO_STYLE}}
{{RESULT}}                         fixed result sentence (template text)
```

| Slot | Label | Today's labels and tokens | Choice source | Default coupling | Swappable |
| --- | --- | --- | --- | --- | --- |
| Pose | `Pose:` | `Pose:` with `VIEW` or `POSE`; bare `POSE`, `VIEW` | `studio/views`, `motion/*` | Brings Expression and Gaze | Yes (one dropdown) |
| Gesture | `Gesture:` | `Gesture:` (2) | `studio/gesture` | None | Later |
| Expression | `Expression:` | `Expression:` (10) | `motion/expressions` | From the pose | Yes |
| Gaze | `Gaze:` | `Gaze:` (4); inside `Eyes:` | `motion/gaze` | From the pose | Yes |
| Wearing | `Wearing:` | Wearing, Clothing, Result; `Wearing` with no colon | `wardrobe/clothing`, `wardrobe/swimwear`, `wardrobe/armor` | Brings Footwear | Yes (pilot) |
| Footwear | `Footwear:` | Legs & feet, Legs and feet, Footwear | `wardrobe/footwear` | From the outfit | Yes |
| Headwear, Jewelry, Arms, Back | Same | Same (6 to 11 each) | `wardrobe/*` | From the outfit, where a card sets it | Later |
| Background | `Background:` | Background, Environment, Location, Studio backdrop, Background and lighting | `backgrounds/*` | None | Yes |
| Setting | `Setting:` | Bare `REALM`; `Setting`, `World` in scene beats | `realms`, `themes` | None | Later |
| Lighting | `Lighting:` | `Lighting:` (13) | `studio/lighting` | None | Yes |
| Camera, Framing | `Camera:`, `Framing:` | Camera; Framing or Shot | `studio/photography`, `studio/framing` | None | Later |
| Body fields | `Body:` lines, or one label per field (open) | Body, Figure, Physique, Bust; bare `BODY_CONTOUR` | Hero card physique, explicit body type | Fixed for named heroes | Test subjects only |
| Hair | `Hair:` and `Hair color:` (open) | `Hair:` used twice; `ALPHA_HAIR`, `HAIR_POLICY` joins | Hero card; `cosmetics/highlights` | Fixed for named heroes | Later |
| Eyes | `Eyes:` and `Eyes effect:` (open) | `Eyes:` for colour, lashes, detail or gaze; bare `EYE_EFFECT` | Hero card | Fixed | No |
| Makeup | `Makeup:` | Bare `MAKEUP_LINE` (carries its own label) | `cosmetics/makeup` | Hero default | Later |
| Effects | `Effects:` | Bare `EFFECTS` (8) | `wardrobe/effects` | None | Later |
| Style | `Style:` (open) | Bare `PHOTO_STYLE` (11) | `studio/photography` | None | No |

Notes on the proposal:

- The `Hair color:` and `Eyes effect:` forms follow the user's "standard
  label plus a qualifier" idea (`Hair <qualifier>:`); the qualifier set
  is not settled (see [open questions](#open-questions)).
- Retired labels: Environment, Location, Studio backdrop, Background and
  lighting, Clothing, Legs & feet, Legs and feet, Figure, Physique and
  Shot. `Result:` stays a fixed sentence, not a slot label.
- `KEEP_LINE`, `STRIP`, `EXTRAS`, `BREEZE` and the `ALPHA_*` sentences are
  generator-built instructions, not slots; they stay as template text or
  move into the task sentence.
- "Swappable" marks the first client dropdowns (the pilot is Female
  1_Alpha outfits); "Later" slots follow the same skeleton but are filled
  only by the generator for now.
- Choice sources are today's `data/art` folders. How a set or base set
  limits a list (for example only dresses and gowns) is still open, as
  the user noted in the choice-sources answer.

**Skeleton review (user, December 30, night):** `colour` is the label
spelling; `PHOTO_STYLE` gets `Photography:`; split out only what is worth
swapping (bust, hair and similar), with a catch-all line for the rest; no
order test now, since renders come later. Qwen21 may prefer no labels or
plain sentences, so a later generator flag may render slots without
labels (PV2). The resulting rules are in the
[art prompt slots design](../../design/art-prompt-slots.md), which
supersedes the proposal above where they differ.

## Template-by-template audit (Beacon, December 30, night)

The earlier passes read labels and tokens only. This pass read every one
of the 49 prompt templates under `data/art/_templates` (38 heroes, 6
brand, 3 dragons, 1 card art, and the FireRed face-lock paragraph) against
the [skeleton](../../design/art-prompt-slots.md#template-skeleton):

- **Cards:** how many non-archived `data/art` cards name the template in
  their top-level `template` field. A deeper scan of `data/` and
  `workflows/` found no other reference except those noted.
- **Skeleton slots:** how many of the 31 skeleton slots the prompt part
  fills, counting today's equivalent tokens (for example `VIEW` for Pose).
- **Bare tokens:** tokens on a line of their own with no label.
- **Similarity:** pairwise text similarity of the prompt parts
  (`difflib`); pairs at 0.85 or more were diffed line by line.
- **Fixed text:** every prompt line with five or more words of fixed
  wording, read by hand.

| Template | Cards | Skeleton slots | Bare tokens | Proposed action |
| --- | ---: | ---: | ---: | --- |
| `brand/emblem-logo.txt` | 2 | 0 | 0 | Keep. One-off brand art; its fixed scene text is the design. |
| `brand/harmonize.txt` | 1 | 0 | 0 | Keep (brand). |
| `brand/icon-element.txt` | 10 | 0 | 0 | Keep (brand). |
| `brand/keyart-poster.txt` | 1 | 0 | 0 | Keep (brand). |
| `brand/plate.txt` | 1 | 0 | 0 | Keep (brand). |
| `brand/title-lockup.txt` | 1 | 0 | 0 | Keep (brand). |
| `cards/card-art.txt` | 174 | 2 | 0 | Keep. Own token set (style, lore, grandeur); outside the hero slots. |
| `dragons/head-dragon.txt` | 10 | 0 | 3 | Slot lines: the camera, background, lighting and head direction are fixed text; `backgrounds/studio/light-grey-seamless.json` already exists. |
| `dragons/pose-dragon.txt` | 10 | 0 | 3 | Slot lines: fixed camera, background, lighting and a fixed stance (needs dragon pose pieces). |
| `dragons/scene-lair-dragon.txt` | 10 | 3 | 5 | Slot lines: fixed camera and realm sentence. |
| `heroes/0_Edit/edit-cleanup-human.txt` | 76 | 17 | 14 | Keep. Label its 14 bare tokens (mostly `CUSTOM_*`). |
| `heroes/0_Edit/edit-reference-human.txt` | 0 | 7 | 1 | Archive. No card uses it; 0.91 alike to `prime-outfit-reference`. |
| `heroes/1_Alpha/alpha-reference-human.txt` | 732 | 18 | 6 | Keep (the main Alpha template). Label its bare tokens. |
| `heroes/1_Alpha/bare-human.txt` | 5 | 9 | 2 | Merge with `bare-male`: identical apart from her/his. |
| `heroes/1_Alpha/bare-male-human.txt` | 5 | 9 | 2 | Merge into `bare` (pronoun token). |
| `heroes/1_Alpha/bare-preserve-prime-human.txt` | 5 | 8 | 1 | Review: differs from `bare` only in the keep sentence (critical details win, or preserve the source). Could be `bare` with a keep policy. |
| `heroes/1_Alpha/experiments/bare-base-human.txt` | 4 | 14 | 3 | Merge with `bare-neutral` (0.98): only the wearing piece differs. Fixed gaze in the Eyes line. |
| `heroes/1_Alpha/experiments/bare-neutral-human.txt` | 4 | 14 | 3 | Merge into `bare-base`; `Wearing nothing but:` becomes `Wearing:`. |
| `heroes/1_Alpha/experiments/celestial-experiment-human.txt` | 0 | 9 | 2 | Archive. No card uses it; drop its key-details entry in `gen_prompt.py`. |
| `heroes/1_Alpha/firered-prime-face-lock.txt` | 0 | 0 | 0 | Move. Not a template: a paragraph `workspaces.json` (`primeFace`) puts in front of the FireRed Prime prompt. Belongs with the policy pieces. |
| `heroes/1_Alpha/footwear-preserve-reference-human.txt` | 30 | 8 | 3 | Keep. Labels. |
| `heroes/1_Alpha/pose-female-human.txt` | 55 | 14 | 3 | Merge with `pose-male` after resolving drift (female has key block, lips, lashes; male has view and hair-policy negatives). Fixed gaze in the Eyes line. |
| `heroes/1_Alpha/pose-male-human.txt` | 21 | 13 | 2 | Merge into `pose` (see female). |
| `heroes/1_Alpha/prime-outfit-reference-human.txt` | 0 | 6 | 1 | Archive. No card uses it. |
| `heroes/2_Studies/hair-human.txt` | 84 | 3 | 4 | Keep (own stage). Fixed photography line becomes `Photography:`. |
| `heroes/2_Studies/hair-preserve-reference-human.txt` | 2 | 1 | 3 | Keep. Fixed `Pose:` and `Background and lighting:` preserve sentences; `edits/policies/pose-preserve.json` and `background-preserve.json` exist. |
| `heroes/2_Studies/head-direction-reference-human.txt` | 4 | 4 | 3 | Keep. Fixed photography line. |
| `heroes/2_Studies/head-human.txt` | 33 | 6 | 3 | Keep. Fixed eyes line and photography line. |
| `heroes/2_Studies/motion-human.txt` | 58 | 6 | 5 | Keep. Fixed photography line. |
| `heroes/2_Studies/motion-preserve-reference-human.txt` | 3 | 4 | 3 | Keep. Fixed background preserve sentence. |
| `heroes/2_Studies/pose-direction-reference-human.txt` | 3 | 3 | 2 | Keep. `Pose:` line hard-codes the A-pose before `{{VIEW}}`. |
| `heroes/2_Studies/pose-view-human.txt` | 15 | 4 | 3 | Keep. Fixed A-pose stance sentence conflicts with a swappable Pose. |
| `heroes/3_Layers/layer-preserve-reference-human.txt` | 2 | 1 | 0 | Keep. Fixed pose and background preserve sentences. |
| `heroes/4_Wardrobe/armor-human.txt` | 225 | 9 | 4 | Merge with `clothing` (0.96): only optional `Back:` and `Holding` lines differ. |
| `heroes/4_Wardrobe/clothing-human.txt` | 168 | 8 | 4 | Merge into one wardrobe template. |
| `heroes/4_Wardrobe/outfit-replace-reference-human.txt` | 2 | 8 | 2 | Keep. `Legs and feet:` label. |
| `heroes/4_Wardrobe/showcase-human.txt` | 28 | 13 | 8 | Keep (studio stage), on the skeleton. `Studio backdrop:` label. |
| `heroes/4_Wardrobe/showcase-photo-human.txt` | 71 | 12 | 8 | Merge with `showcase-photo-male`: identical apart from her/him. |
| `heroes/4_Wardrobe/showcase-photo-male-human.txt` | 18 | 12 | 8 | Merge into `showcase-photo`. |
| `heroes/5_Scenes/scene-combat-human.txt` | 10 | 11 | 6 | Merge into one complete-scene template: differs only in optional lines and the header. |
| `heroes/5_Scenes/scene-glamour-human.txt` | 47 | 13 | 8 | Merge into the complete-scene template; its photography wording becomes a piece. |
| `heroes/5_Scenes/scene-minimal-human.txt` | 8 | 8 | 6 | Merge into the complete-scene template. |
| `heroes/5_Scenes/scene-replace-reference-human.txt` | 2 | 11 | 5 | Keep (reference family). |
| `heroes/5_Scenes/scene-staged-human.txt` | 84 | 8 | 5 | Keep (staged pass). Fixed breeze and framing lines; `BREEZE` and `FRAMING` exist as tokens elsewhere. |
| `heroes/5_Scenes/scene-with-companion-human.txt` | 138 | 15 | 8 | Merge into the complete-scene template (`?Companion:`). |
| `heroes/5_Scenes/scene-with-outfit-human.txt` | 378 | 14 | 8 | Base for the complete-scene template. |
| `heroes/6_Finish/final-human.txt` | 2 | 0 | 1 | Keep. No slots by design. |
| `heroes/6_Finish/polish-human.txt` | 2 | 0 | 1 | Keep. No slots by design. |

### Consolidation

Separate templates per stage and purpose stay (user, December 30). These
are copies without a purpose of their own:

- **Female and male copies** that differ only in pronouns: `bare` and
  `bare-male`, `showcase-photo` and `showcase-photo-male` (similarity 1.0).
  `pose-female` and `pose-male` (0.86) started as a pair and have drifted:
  the female copy gained the key-details block, lips and lashes, the male
  copy the view and hair-policy negatives. A pronoun token (the generator
  already knows the sex) merges each pair; the drift needs a decision per
  line.
- **Optional-line variants:** `armor` and `clothing` (0.96) differ only by
  the `Back:` and `Holding` lines; `scene-with-outfit`,
  `scene-with-companion`, `scene-combat`, `scene-glamour` and
  `scene-minimal` (0.83 to 0.97, 581 cards together) differ only in which
  optional lines they have, the photography wording and the header. With
  every slot as an optional line, each group becomes one template, and
  the variant becomes the card's choice of pieces.
- **Wearing-piece variants:** `bare-base` and `bare-neutral` (0.98) differ
  only in the wearing piece (`BARE_BASE` or `BASE_LAYER`).
- **Unused:** `edit-reference`, `prime-outfit-reference` (each 0.91 alike
  to the other) and `celestial-experiment` have no cards.
  `data/art/README.md` keeps `edit-reference` "for compatibility".
- **Not a template:** `firered-prime-face-lock.txt` is a paragraph
  `workspaces.json` (`primeFace`) puts in front of the FireRed Prime
  prompt.

If all of these are taken, the 38 hero templates become about 26, and the
scene stage goes from six templates to two (complete and staged) plus the
reference one.

### Fixed text that belongs in data/art

- **Photography line.** 18 templates hard-code a camera sentence in nine
  wordings ("Photo-realistic full-body shot, head to toe, 85mm portrait
  photography, razor-sharp focus, soft depth of field" and variants for
  studio, glamour, beauty and lifestyle). Eleven others use
  `{{PHOTO_STYLE}}`, and `studio/photography` holds the
  `base-female-85mm`, `base-male-85mm` and `beauty-85mm` pieces. Each
  wording becomes a photography piece, chosen through `Photography:`.
- **Gaze.** The Eyes line in `pose-female`, `pose-male`, `bare-base` and
  `bare-neutral` fixes "looking straight at the camera"; `head` fixes
  "natural studio eyes". A swappable Gaze conflicts with both.
- **Pose.** `pose-view` fixes an A-pose stance sentence and
  `pose-direction-reference` puts "Standing A-pose, ..." before
  `{{VIEW}}` on the `Pose:` line. The dragon templates fix the stance
  and head direction.
- **Preserve sentences.** The reference templates write "Pose: Preserve
  the incoming pose and framing", "Background and lighting: Preserve the
  incoming setting and lighting" and similar, while
  `edits/policies/pose-preserve.json`, `background-preserve.json`,
  `framing-preserve.json` and `hair-preserve.json` exist. About ten
  wordings of the "Result: Preserve the person's recognizable face, ..."
  sentence appear; `KEEP_LINE` (`_settings/phrases.json`) is the shared
  form for the classic stages.
- **Scene staging.** `scene-staged` fixes "A light breeze moves the
  clothing..." (the generator has `BREEZE` and `defaultBreeze`) and "Full-body hero
  framing, slight low camera angle" (`studio/framing` holds framing
  pieces).
- **Dragons.** Background and lighting are fixed as "a plain neutral
  light-grey seamless studio backdrop. Even soft neutral frontal studio
  lighting"; the same look is `backgrounds/studio/light-grey-seamless.json`.
- Brand templates are one-off compositions and keep their text.

### Slot the skeleton missed

`Holding {{HOLDING}}` (armor and the scene family) has no colon and no
skeleton line. It is a prop or weapon slot (`wardrobe/props`,
`wardrobe/weapons`) and should be `?Holding: {{HOLDING}}`.

### Generator knowledge keyed by template file name

`gen_prompt.py` holds per-template facts by file name: the key-details
defaults (`TEMPLATE_KEY_DEFAULTS`, about 25 names), default view,
photography, background, lighting and camera pieces for four Alpha
templates, and the negative-order rule for two templates. Merging or
renaming templates breaks these silently. Proposal: each template declares
them itself (a header block inside the `.txt`, user, December 30), and the
generator reads that instead of file names.

## Template audit decisions (user, December 30, late night)

Given through a question form; summarized here because the form answers
were not kept word for word. The chat messages around them are in the
verbatim sources below.

1. **Consolidation:** every proposed merge is approved, including folding
   `bare-preserve-prime` into `bare`. With optional `?` lines, lines such
   as `Jewelry:` may now appear in scenes that left them out; that is
   accepted. Further merges can be revisited later.
2. **Fixed text:** all six categories move into pieces (photography,
   gaze, pose, preserve sentences, scene staging, dragons). The user calls
   this long-intended debt.
3. **Template metadata** lives in a header block inside the `.txt`, not a
   sidecar file.
4. **Timing:** start the low-impact changes now in small chunks.
   Regeneration is local validation only; nothing is deployed until the
   user and Harbor sync up. Harbor's renames of ST node code and generated
   file names, and the later AT30 reorganization of `data/art`, come
   after; check each chunk against them.
5. **Template names:** renaming is in scope for templates whose name no
   longer fits after a merge or scope change, and for any poorly named
   template, touched or not.

## Pose slice findings (Beacon, January 1)

Found while making the V3 generator emit one workflow per pose group:

1. **Poses had two homes.** The `0_Edit` pose texts come from the body
   views, `data/art/studio/views/body/*.json` (a `description`, used by
   cards as `components.view`: 833 card references), but the catalogue
   read only `data/art/motion`. The design already named both homes. The
   builder now publishes the 34 body views as Pose choices in a
   `views/body` group (`Views › Body`), with only a `pose` line; head
   views are not poses. The catalogue went from 253 to 287 poses in 64
   groups.
2. **Set pose lists missed base-set cards.** A set that takes base sets
   (`sovereign-females` has `"bases": ["human"]`) gets most of its cards
   from the base-set expansion, so a list built from the set's own files
   hid 4 of its 6 Edit poses. Set lists now count each set's effective
   cards through the generator's own `base_sets` expansion:
   `sovereign-females` went from 31 to 68 poses.
3. **A pose also writes a negative line.** A view's `negatives` are the
   first line of the negative prompt, but ST Adaptations swapped only the
   positive prompt, so at first only 4 of the 6 Female `0_Edit` poses
   could collapse. Agreed with Harbor (Q-3747a11e71cd-12, option a): the
   catalogue publishes each view's `negatives`, the negative goes through
   ST Adaptations, which swaps that line with the pose, and all 6 poses
   are now `pose/Pose.json`.
4. **The deluxe poses are signature pairs.** The 9 `0_Edit/deluxe`
   workflows also differ in their `Wearing:`, edit and result lines, so
   they are pose and outfit pairs, not pose copies. They stay separate and
   are a candidate for the 1b Wearing swap.
5. **Edit pose text must override the input's pose.** In Harbor's
   end-to-end renders from a seated car photo, six picks changed the pose,
   but `crouched-forward-camera` kept the seat across three seeds, even
   though the swap itself was correct. A pose that reads as close to the
   input's pose needs explicit grounding. The shared view now adds
   "Crouch low on the ground with the weight on the balls of the feet,
   clear of any seat" and the negatives `sitting, seated, chair`. This
   keeps one home for the pose, so the fix reaches every set
   (4,441 prompts and workflows regenerated) and the catalogue. Harbor's
   re-render now crouches clear of the seat. Across all 40 V3
   `Female/0_Edit` workflows × 3 photos (head shot, standing, seated)
   the crouch took in 118 of 120. On the seated photo, workflows that
   keep the scene crouch on or just in front of the seat. "On the floor"
   wording is held until that matters.

## Wearing slice findings (Beacon, January 2)

Read from the V3 make of Sovereign Females `1_Alpha` (776 copies become
65 workflows; the design's
[Wearing slot](../../design/art-prompt-slots.md#wearing-slot-phase-1b-pilot-january-1)
records the rules).

1. **Prime, Variant and Bare base cards do not follow the skeleton.**
   `1_Alpha/1_Prime/1_Prime*`, `1_Prime/variant/*`, `2_Bare/base/*` and
   `2_Bare/neutral/*` put the pose on an unlabelled line (no `Pose:`),
   so no pose choice is found. The Prime ones also embed a feet sentence
   in `Wearing:` that changes with the pose ("bare feet planted flat on
   the floor, slightly apart ..." for three-quarter, "bare feet with
   natural relaxed toes" for the crouch), and `neutral` uses the label
   `Wearing nothing but:`. Their pose copies stay separate (17
   workflows). Fix in the data (a `Pose:` label in those templates, the
   feet sentence moved to `Footwear:`, the label normalised); it changes
   renders, so the user decides. **Fixed January 2** (user: "address the
   issues and refactor things to get them aligned"); see
   [Template alignment results](#template-alignment-results-beacon-january-2).
2. **Outliers name themselves by the line that differs.** The runway
   figure is a `Body:` override on 5 outfits (`Gowns_Body`: Grecian
   Goddess and Long Evening gowns; `Bikini_Body`: multicolour triangle,
   sarong and studio bikinis); the `source` Apose and Three-Quarter
   references differ from the Grounded ones in `Hair:` (`Source_Hair`).
3. **The `clear-props-for-outfit` cards are reference variants**
   (halter, gown, silk, source). Their Wearing is not a catalogue piece,
   so they collapse over pose only, in their own folders.
4. **`source/three-quarter/Three_Quarter.json` stays alone**: its base
   card's pose text is not a published pose.

## Template alignment results (Beacon, January 2)

The user asked to find the cases where templates and data deviate from
the slot contract and refactor them ("Part of this work is finding out
those different types of cases and dealing with them"). The survey ran
the registry over every hero template and the BS1e checker
(`tools/prompts/check_slots.py`) over every prompt. The rules are in the
[slot design](../../design/art-prompt-slots.md#template-skeleton).

| Case | Deviation | Fix |
| --- | --- | --- |
| A | Pose on a bare `{{VIEW}}`/`{{POSE}}` line (Alpha Prime, Variant, Bare; Wardrobe, Scenes) | `Pose: {{VIEW}}` / `Pose: {{POSE}}`; 2_Studies head and pose-view use `View: {{VIEW}}` |
| B | `Wearing {{WEARING}}` without a colon | `Wearing: {{WEARING}}` |
| C | Legacy `Legs & feet:` / `Legs and feet:` | `Footwear:` |
| D | Four background labels (`Environment:`, `Studio backdrop:`, `Location:`, `Background:`) | Deferred to the Environment slice (no Background slot yet) |
| E | `Wearing nothing but:` | `Wearing: nothing but {{BASE_LAYER}}` |
| F | Feet nested in Wearing: 25 swimwear pieces and Angelica's bikini ended `; {{FOOTWEAR}}`, so the Prime's feet hid in `Wearing:` and outfit cards stated them twice | Tail removed; Alpha templates gained `?Footwear: {{FOOTWEAR}}`; the generator nests only `{{SHEEN}}` |
| G | `{{VIEW_NEG}}` missing from `pose-female` | `?{{VIEW_NEG}},` added |
| H | View pieces embedded their label (13 `View:`, 2 `Standing A-pose:`) | Pieces hold values only |
| I | Five outfit pieces hard-coded shoes at the end of the description (`leggings-and-crop-top` "matching flat trainers"; `boy-short-bikini`, `sarong-and-bikini`, `silk-slip-set` flat sandals; `multicolor-triangle-bikini` heels) while their cards chose other footwear | Tail removed; the cards' footwear pieces apply |
| J | A fixed `Head:` instruction in the Bare templates used a Pose-slot keyword, so no pose choice matched | Unlabelled sentence |
| K | Templates put a period after the slot token (`Footwear: {{FOOTWEAR}}.`), which a swap drops, so values stopped matching their choices | Slot lines end with the value |

Results:

- The checker's legacy-label lines fell from 10,952 to 13 (hand-made
  `_reference` and Drakness curated files, left alone); lines without a
  primary slot fell from 76,795 to 56,629. The rest are intentional:
  Armor and Clothing keep the incoming pose, Head and View studies are
  view-only, 3_Footwear preserves the outfit, Bare Figure's result line
  is fixed text, dragons use their own templates.
- Sovereign Females V3 Alpha: 65 workflows become 53. Prime, Variant,
  Bare Base and Bare Neutral are one workflow each (Footwear follows the
  pose as a swappable pick: `barefoot-a-pose` for the A-pose,
  `barefoot-flexible` for the crouch). The 3_Footwear prompts did not
  change.
- Kept as data, not deviations: themed male outfits and clothing sets
  whose boots or sandals are part of the garment ("tucked into boots"),
  trunks and athletic pieces ending "bare feet", and the bare skin-study
  edits that name the feet as skin to keep.

Still open: D (Environment slice), the `clear-props-for-outfit`
reference variants (user decision), `source/three-quarter`, and the
runway-figure `Body:` and Source `Hair:` outliers.

## User source (verbatim, December 30)

The consistency request and the answers behind the December 30
decisions above.

<!-- markdownlint-disable MD013 -->

``````text
So - the big question I have is whether or not any of the data/art documents and out early ideation work may need more adjustments or re-alignments with things we leared in building out the ST panels in comfyui and and how those are working.  There are likely some mis-matches in what we envisioned prior to that work that we'll need to adjust and one key aspect is that we're looking to get a consistent approach to how the generator works along with how the comfy panels and custom nodes are working.  Like if the generator uses a set of poses for pre-generated workflows with full poses, the same list of poses available in data/art need to be available in the comfy ui "drop downs" to select poses.  That's just one example.  That may mean that some of our data/art needs clean-up if poses are spread all over the place and the templates don't have a Pose: item in it that they should.  So that's sort of the background analysis, deep discovery and planning we can work through in parallel with work Harbor is doing on some of the custom nodes and panels now and making sure that how the prefix works in the ui is same logic as how the pre-filled prefix was updated by the generator.  Just one example of the strong need for consistency.   There may also be other places where we're hard-coding different things like the list of engines in multiple places.  Those are all critical findings if we see those sorts of mis-matches and mis-alignments.  The goal of the work is ultimately to support both a) pre-generated workflows that are fully populated with all tags expanded and b) partially filled in pre-generated workflows where some tags are either left unpopulated or populated in a way that the client can easily swap out a "Pose:", "Background", "Lighting:", "Expression:", "Wearing:" or other items in the client - but it's based on the values we'd want to define as available in a "_set" or "_base_set".  So, instead of having to create things like we did with _base_set/female/1_Alpha/4_Outfits and have all those duplicated or present there - we'd come up with a mechanism where we could make a single 4_Outfits workflow and then the client could choose which outfit in the client from a .json file we published to the client - but it would come from the list of wardrobes either in the _set, _base_set or even if we just point to a directory like data/art/wardrobe and want to make those available.  The single workflow would core things in the workflow and maybe it's fully populated with one example and we can easily replace items at runtime from the client.  Does this all make sense and ask me questions if you don't understand or when you find gaps that need reconciliattion.  My thought now might be different than my thoughts or ideas from a few weeks back as I learned new things as we build the panels.
``````

``````text
Pose versus view: This might be a case where we want to standardize on what we call things in the templates and get to a single approach that makes sense for both.  Sometimes we consolidated things in the template either merging tags into a new tag that does more than just a Pose:  Because sometimes the expression is separate from a pose and sometimes the Pose included both.  So that's more discussion - but the goal is to keep selections simple, but separate in the client - so maybe both Pose and Expression are drop-downs and we don't want them to conflict.  The problem is that not all templates support all tags and they are not all consistent.  Sometimes on purpose, sometimes it might be due to drift over time and solving gaps or problems with one-offs that were faster than refactoring and consistency.
``````

``````text
Choice sources: I think we need all-of-the-above, but we also need managing the data/art simple - because the list of selections can be quite long if we pull from the entire suite of data/art and the concept of a _set or _base_set was that we were curating and picking which pieces of data/art were pre-genreating workflows and that was how things were restricted.  But with a more dynamic approach we still need a simple and easy way to define just how much of the entire data/art is available to the client.  So maybe within a _set we can reference some sub-directories under the entire wardrobe - like just offering dresses and gowns within the female base_set and in the _set we add bikini references.  So we'd just need to sort this out.  But maybe something more simple like expressions, motions are more "global" type items that come from the catalog and are always there.  So all concepts need to be sorted out.
``````

``````text
Naming: Harbor is working on the rules to get things all consistent, but the goal would be that the poses do become the variant and the other parts of the path are broken out properly in the prefix node.  So this will need to re-visiting once he sorts out his complications we're finding with gaps.
``````

``````text
Scope: Record the finding, but I want to tackle the Poses first and then Wardrobes and other areas where we've "blown out" the number of workflows.  Then we can tackle other things like Background, Environment, etc... but in cases like scenes - I expect to have more pre-genreated workflows so that I don't always have to "re-pick" all the options and the pre-generated ones are already curated from the generator.  But maybe they still allow me to override the pose, wardrobe, etc... in each one - but by default we'd just use what already is selected in that workflow.  Basically that applies to all levels where we would have a default workflow that is fully runnable by the native "run" of a workflow, but if we use the ST Queue or Queue Folder node we can choose the different options.  Hope that also make sense.
``````

``````text
Other: Ultimately, I think many, many things will be swappable after we prove a few - but the ones that offer most flexibility in the gui or reduce the vast number of pre-generated workflows in the lower stages are the targets.  Having a combination of pre-generated workflows with all the choices built in for repetative (low phases) or curated (scenes or character specific wardrobes and outfits) is important since many of those signature wardrobes and such will stay - and maybe this also indicates that in some cases, a workflow is "protected" and not swappable (that's just another concept to put into a definition of the data/art for key things) -- or it requires some other convention to specify which pieces are swappable and which are not.  That may complicate things - so for now we'll just leave any thing we consider swappable as public in all pre-generated workflows and have that as an open topic to discuss later IF we need to.  Maybe I won't care by the time I see it all working or maybe I do care.
``````

``````text
Figure: is not a Pose:  It's just the concatenation of the Body, Hair, and other items in the art - so don't confuse Figure with a Pose in the analysis.  View, that's a different story.  So just make sure we don't have content in the analysis that isn't verified by reading the prompts output where there may be questions on what goes into that.  At least to my knowledge Figure: never includes a specific pose, gesture or expression.
``````

``````text
I agree that sometimes we have tags {{POSE}} or any tag without a static "Pose:" in front of it - and that was also due to drift or hacking away at templates and some older and some newer.  I don't know for sure which one works best with Qwen21 as that will be the new standard and the templates and art files were tuned for older Qwen and I have found that we definitely need to make adjustments in the templates as well as art in certain cases.  But consistency is still a priority at the end outcome and being able to have certain tags as swappable is also important - but the flexible nature of things in the generator to concatenate various items into a single {{TAG}} in a template might come back to bite us when it comes to things being swappable - so we'll need to uncover those and discuss them when we see them in templates.
``````

``````text
Let's continue the deep analysis to uncover the areas where things are combined based on the current logic like Figure: and maybe there is a path to resolution that in the output including the standard "Body:", "Hair:" etc... it actually expands them into the various items instead of one long concatenated string.  Then those items could potentially be avaiable as things to swap out?  Just a thought that might be one path to resolution.
``````

``````text
Combined-tag answers: Motion: I like option 1 - but that does need testing to make sure we don't complicate the underlying art for a scene, but it does get to more standard approach.  Figure: We should split into standard tags we already have and some will be swappable, but we need to figure out which ones as we go.  Palette: client-map.  Leaks: ai.  Notes: Good progress on planning
``````

``````text
One other option is we unwind some or all of the concatenation and we fix all the templates and all the data/art to always have a single and consistent use of the TAGS and art - but that feels like a larger task to undergo - but if it's necessary for a swappable tag - then maybe we do just that.  It would reduce the complexity in the generator and simplify the enumeration of tags - but may tease out some other gaps in the process.  That said, sometimes the combined string was useful in the past, so that's why it existed as a short-cut to make older templates "work" without changing the templates.
``````

``````text
Pilot form answers: footwear=both, view=Those would be handled by Poses and not outfit x choice - since those are all pre-wired poses.  So the outfit choice is separate from the pose choice which both are built into that single workflow, categories=tidy-folders, figureOverrides=Those items are beyond the poses - but yes, some of them are likely to be swappable - but when we get to a character, typically they are pre-defined for the character in their main .json so we might now want to swap - but general ones in Test like Female and Male and even Sarazin and Nizaras should be more flexible as those are truly places to test things on different incoming characters., gazeLines=swappable, pilot=I am open to working on either outfits or poses - which ever is the least complicated to pilot this with and not make it overly complicated and prove the drop-down and swappable pieces., notes=Keep on digging and asking questions
``````

``````text
Footwear/negatives/stages/scope form answers: footwearLeak=I am not entire sure what makes the most sense and how many places where we bundle in footwear into an outfit vs. having the outfit just focus on the bodywear.  I guess, I am not sure the best way.  I'd want to understand just how many place specify footwear as a separte item vs. buried in their prompts so we can eliminate duplication and come up with the best approach.  You recommendation after the audit iwll be key., negatives=Nah - I think that the negative is mainly targeted at the general prompt.  If we have ones that are so specific - those negatives may need to be adjusted anyway as what I have found is the best focus is on most common negatives to avoid ALWAYS and it's rare that a negative impacts the final output., stages=drop, pilotScope=female-alpha
``````

``````text
Footwear decision form answers: approach=I approve the recommendation and we also need to address the drift in the tags as we standardize on it.  Footwear should just describe the footwear the other tags describe placement of feet.  If we need Legs separate we can do that as well.  There's a bunch of places where the templates didn't use all the tags and hence things were just thrown into other data art to get them to work, coupled=neutral, labels=footwear-wearing, next=pose-audit
``````

``````text
Once you're done with the audit, we can do Q&A and figure out what else to audit - many other things are a bit more consistent - but there may still be drift in Figure and how that all worked and what things it did and didn't include.  Again more template drift that should be fixed.  Just so we can we more consistent and it's easy to see what a template can and can't allow to be injected.  And now that we have the ? optional portion of tags (which we did not when certain other things were included in data/art) we can always include a footwear tag and if it's not provided in the art or picked in the gui - then it just doesn't show anything and it let's the model figure out what it wants to do based on the imcoming image
``````

``````text
Pose-family form answers: poseRule=I like that -but then need to make sure that if we want an expression in a motion (which is highly likely) we need to sort out how to combine them into a single art file - where a motion also references a default expression so that if you simply pick that motion it brings along the expression.  That sort of reference is what some of the outfits that need footwear should do as well.  That's the power of how the art is setup to allow those things to be defined and that way if you swap it, it swaps properly and we're always using the consistent tags, but we can couple things together by default.  Like having a swimsuit default to heels or a bare feet or flip-flops based on the type of swimsuit.  So keep that in mind in the recommendation when we're re-evaluating art and there might be places where outfits are missing footwear today and we'd want to specify a default that could be overridden in the data/art or the gui, viewVsMotion=one-dropdown, sceneBeats=lock, nextAudits=slot-matrix, figure, background, hair-face, palette
``````

``````text
Label and documentation form answers: background=two, emptySlot=default-required, figureSex=explicit, labels=I'm a little concerned with making so many unique labels for the same things if we can settle on a more consistent and smaller set for effects or other things to add on top of the standard Hair: and Eyes: - so maybe each has a Hair xxx: and Eyes xxx: as extended fields that can includ emore?  MAybe needs more thought?, next=skeleton, notes=It's good to do all this analysis and then we can set the direction, start in small chunks and adapt as I see things evolve or get more into the weeds on what it actually looks like or we start testing and find potential issues with the rendering.  Nothing is ever FINAL design, but we do need a design document after we complete the analysis - which reminds me, much of this should be in a docs/analysis document and not in the docs/plan directly as the plan is a plan and not a design or deep analysis.  It can include details to help execute, but we need to be better about the documentation of analysis work, design work and plans - which Harbor did for his pieces of work.  So we can do the same.   That would also mean removing excess analysis or design from the plans and keeping on that's needed and/or refer to the docs plan.  Either work - but reading the plan can just be a bunch of links, context is still important in a plan - but excess duplication of details is not good either.
``````

``````text
Skeleton review answers: qualifier=Do we have other tags are include spaces or are they all one-word items and what is the most logical name to use, if we keep those tags embedded into the prompts like we do now?  , spelling=Well - we can go with colour - it's not my favorite, but it seems to be one that AI tends to like, body=I thought that we had Bust separated normally - but yes there are cases where Body is used to contatenate lines together ... in general to swap things out - like just a Bust, it needs it's own tag and shouldn't be combined.  Again, I'd want to see a simple list of things that we know we want split out based on how all the templates work and that Body would be used for a specific purpose and if we need a few other items split we can - especially if we already have those elements defined separate on the Hero and we later "forced" things into Body as a catch-all.  But, if needed we could have a catch-all for things as well - so we DON'T force to many extra tags.  The AI models don't generally need them - it's really only for things that we do want swappable that are a priority - but Bust, Hair, etc... those things are likely things to want to swap out ... some other, maybe not so much - but if something isn't rendering quite right with the default hero data - I may choose to override it in the GUI to see if it renders better with other options available., style=Photography:, order=No, the renders are something that we'll want to work with as we truly get started.  Just setting the direction is critical and maybe one thing in the generator is having a flag (for testing Qwen21 and other engines) that omits or removes some of the leading xxxx: items in the prompt and potentially concatenates certain sections into a single "paragraph".   That's the thing I haven't been able to figure out in testing with Qwen21.  It actually pays very close attention to the prompts (more than current Qwen) and I don't yet know whether or not the leading tokens xxx: are good or bad for that engine or if just human text without all that is better.  If you know what I mean.  I suppose what it might mean instead is replacing some of those with more human type "starting sentences".  Once we figure some of that out - we we'll need to step back and understand what it means to this work.  But that will have to come later and I'll go with the approach we have for now and then adjust., next=Write the design doc (docs/design/art-prompt-slots.md) from the proposal
``````

``````text
Did the analysis look at each and every template .txt and assess the gaps towards the skeleton - it's also possible that with this analysis and work we can consolidate some templates and/or make things more clear and robust in the process.  I am ok with having separate templates for separate stages and purpose so that if we do adjust something for a later stage or earlier stage that needs to re-order the fields in the template to help push more things up front, that's fine - but having some that are duplicated without needing to be - that's a different story.  Or having ones that still have text hard-coded into the template that should be driven from a data/art .json file would also potentially be in scope since we're doing a massive audit and re-fresh of the art and templates.  Harbor is also working out some things with the genreated filenames that may cause us to re-generate all the workflows, rename art files and make adjustments - so the changes in this branch can touch a lot and that's OK
``````

``````text
With one last minute change Harbor is changing a lot of what will be deployed for the ST nodes and panels in terms of the code naming and locations to remove POC and standardize on names - as you can see, I am paying off debt in many places right now.
``````

``````text
Continue the work on the templates, and other things we can do while we wait - all that is fine as I just was indicating - sorry I interrupted you.  I am heading to bed - so you can go as far as you can with the decisions - just don't worry about re-deployment until we sync back up.  But run genreation locally - look for Harbors changes and ensure that his changes to generation naming don't impact your work you are doing.  We haven't touched AT30 and done any major re-organization to data/art - but those things are coming.
``````

``````text
Since we're touching templates a bit - I am also ok with looking that the names of them and if any could use a rename that's also fine, just so we don't have improper names as we change scope or consolidate, even an existing one that we're not touching with a poor name can be updated.
``````

<!-- markdownlint-enable MD013 -->
