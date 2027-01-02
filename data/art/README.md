# `data/art/` — Structure Reference

**Status:** Living document · **Last updated:** 2026-12-08

This is the authoritative explanation of how `data/art/` is organized. Read this before adding any
new hero, race, component, or card-production folder — the goal is that we never have to reshuffle
directories again as heroes, races, dragons, pets, buildings, armor, weapons, and new card
productions get added. **New here? Start with the how-to:** [`docs/art/tutorial-art.md`](../../docs/art/tutorial-art.md)
(and [`tutorial-video.md`](../../docs/art/tutorial-video.md) for animation); this page is the reference behind it.

Referenced from [`docs/art/comfyui-art-pipeline.md`](../../docs/art/comfyui-art-pipeline.md) and
[`docs/art/prompt-pattern.md`](../../docs/art/prompt-pattern.md).

The git-tracked [`likeness-library.json`](likeness-library.json) is operational
photo-library metadata, not generated art direction. Its schema records
stable person/photo references, user-protected
photos and auditable actions; trusted identity sources come from trusted
source folders, and ComfyUI source-photo selection remains in
`workflows/workspaces.json`. Its code and focused tests live under
`tools/art/likeness_library/`; `load_catalog` validates reads and
`save_catalog` validates and atomically writes only the catalogue.
The review gallery exports staged actions using
[`_schema/likeness-action-manifest.schema.json`](_schema/likeness-action-manifest.schema.json);
`bin\likeness-actions.cmd validate|preview` checks those downloads against
current photo IDs, hashes, folders and catalogue ownership without applying
file or metadata changes.
Validation prevents two people from claiming the same current folder.
`likeness audit-core` reports moved-folder and stale-hash
mismatches, and ignores duplicate source IDs for identity decisions.
`bin\validate.cmd` includes the focused tests.

---

## The two layers (this is the core idea — everything else is detail)

1. **Definitions** — reusable facts: who a hero *is* (palette/physique), and reusable style
   pieces (hairstyles, motion/poses, armor/clothing/weapons). These files don't generate anything
   by themselves. Within definitions there's a **specificity spectrum**, most generic to most
   specific — pick the narrowest tier a piece actually needs, default to the widest:
   - **`wardrobe/<kind>/<family>/`** — cross-cutting pieces usable across outfits, heroes, and
     races ("a long sword", "a kite shield", a plain necklace style any outfit could use). The
     default home for a new piece unless it has a real reason to be narrower.
   - **`races/<race-slug>/<kind>/<family>/`** — shared by every hero/NPC of that race, narrower
     than wardrobe but not locked to one named character (a Dark Elf-specific hair texture, an
     Ogre-scaled armor silhouette). Hair currently lives here (`races/human/cosmetics/hair/`).
   - **`heroes/<group>/<hero-slug>/<kind>/`** — signature items unique to ONE named hero (e.g. a
     hero's own signature weapon), living alongside that hero's identity file in the same group
     folder (`heroes/drakn-sisters/drakness/armor/` next to `heroes/drakn-sisters/drakness-thorne.json`).
   A hero can draw from all three tiers at once — most of her look might be wardrobe/race-shared,
   with one or two deliberately unique signature pieces. `motion` sits outside this spectrum
   entirely (its own top-level category) since poses are action, not appearance.
2. **Assembly** (`_sets/<group>/`) — the testing/working folder where a group's hero definition +
   components + a stage template get pulled together into an actual generated prompt. Each
   `_sets/` folder normally matches the definitions-layer group it mirrors
   (`_sets/drakn-sisters/` ↔ `heroes/drakn-sisters/`) — no separate "-set" word needed once it's
   already under `_sets/`. This is deliberately **not** a 1:1 mirror of a game card series — a real
   series (like Sovereign Dawn) can pull from several groups (drakn-sisters today; drakn-bound and
   elder-dragons later), and that series↔group mapping lives on the `data/cards/` side via asset-ID
   references, not via art-side directory nesting. `angel-primes` doesn't correspond to any real
   card series at all. The generic heroes compose shared recipes via
   [Sovereign Females](_sets/sovereign-females/sovereign-females.json)
   and [Sovereign Males](_sets/sovereign-males/sovereign-males.json),
   with their identities under `heroes/sovereign-females/` and
   `heroes/sovereign-males/`. Active prompts use `prompts/sovereign-females/Female/`
   and `prompts/sovereign-males/Male/`. The retained Female reference prompts
   also use the dedicated Female group; twelve reference-only prompts are not
   indexed as generic workflow sources. `1_Alpha` remains a pipeline phase,
   not an extra group division.

Only the **assembly** layer's `tools/generators/gen_prompt.py` output is ever regenerated/committed
as a finished prompt. Everything in the **definitions** layer is only ever *referenced*.

### Decomposed pieces vs. one complete chunk — which do I use?

Some things (Figure, Eyes, Lips, Expression) are always a single inline template line — there's
only ever one of them per render, nothing to swap independently, no reuse benefit. Other things
(jewelry, a cape, a held weapon) are worth pulling into their **own small piece file**, referenced
by *slot name* from a card's `components` dict (see below), specifically when:

- it's plausible you'd **swap it independently** while keeping the rest of the outfit (a different
  weapon with the same armor — this is exactly what `bone-scythe.json` / `bone-dagger.json` prove), or
- it's plausible the **same piece gets reused** across more than one outfit or hero (a generic
  bracelet, a cape, a necklace style).

If neither is true — the piece only ever exists as part of one specific design and swapping it
would stop being "that outfit" — just write it as part of that outfit's own `wearing`/`arms`/etc.
piece under the hero's signature folder. Don't decompose further than the reuse actually needs.

---

## Scopes, themes and kinds: where does a new piece go?

Every piece has two coordinates: a **kind** (what it is) and a **scope** (how widely it applies). Every scope uses
the same internal layout, `<kind>/<family>/<piece>.json`, so a piece can move between scopes without changing shape.

Source-relative instructions live in `reference/` by subject (background,
pose, appearance or wardrobe), not in a particular workflow stage.
Reusable studio framing, lighting, photographic style and figure pieces live
in `studio/`; a scene background remains in its realm under `backgrounds/`.
For example, `reference/background/preserve-scenery.json` keeps the incoming
scenery independently of `studio/lighting/neutral-frontal.json`. Source-relative
pieces require a suitable incoming image, and a set must select each piece in
a slot that its template actually renders. `compatibleStages` describes
intended applicability, not visual acceptance or automatic template use.
Existing `edits/policies/` pieces and their consumers remain in place.

For Alpha `2_Bare`, source cards own pose selection through `components.view`.
The standard Bare Figure uses a relaxed standing view: preserve a natural
standing stance where possible, convert a seated source to standing, and pair
it with `framing-full-length` for head-to-toe output. Base and neutral first
shots select their A-pose explicitly; pose variants select their own view.
`bare-preserve` intentionally leaves the incoming pose unchanged.

### Custom policies across phases

The [shared examples](policies/custom/) are editable pieces, not automatic
defaults. Their `description` supplies instructions; `negatives` supplies
concise exclusions for an engine that actually has a negative prompt.
The [Background Custom assembly](_sets/sovereign-females/female/0_Edit/background/female-edit-background-custom.json)
selects examples for view, background, lighting, camera, result, body, skin,
wearing, hair and eyeliner. It deliberately changes appearance: it is **not** a
source-preserving Background Basic copy. The separate
[Prime Custom assembly](_sets/sovereign-females/female/1_Alpha/1_Prime/custom/female-alpha-prime-custom.json)
reuses the *same* body, skin, hair and eyeliner policies without changing the
shared Female identity. Both are examples for visual review, not accepted looks.
Cleanup, Deluxe, Enhance, Full and Pose each have a matching `*-custom.json`
assembly overriding the base Edit recipe. Their workflow-specific examples
are the `female-edit-custom-<workflow>-*.json` pieces (video examples are
`female-video-custom-*.json`), and they reuse the shared body,
hair-highlight and eyeliner pieces where compatible with the base text. The
shared `edit-custom-<workflow>-<target>.json` policies supply the task, result
and wearing instructions for all six Female examples via `extends`. Each
Female policy uses `replace` with `{{BASE}}` followed by a short local
instruction. This text appears in the prompt. Change the parent for both
Sarazin and Female, or the suffix for Female alone. Other slots such as
background and lighting remain independently selected.

To share an instruction across characters or workflows, select the same path
in each desired assembly. It only affects assemblies that select it; editing a
shared piece affects **all** its consumers on their next generation. Make a
separate piece for character-specific wording. For example:

```json
{
  "components": {
    "custom_body": "data/art/policies/custom/female-edit-custom-background-body.json"
  }
}
```

Keep the assembly's existing components when adding this selection. The
`custom_<target>` key must match the policy's lowercase `target`, and
`compatibleStages` must include the assembly's actual schema stage (for
example Layers often uses `pose`). `mode` defaults to `append`, emitting
`description` beside the selected positive token; empty append policies emit
nothing. `mode: "replace"` requires nonempty text and replaces that token and
its matching token-based negatives. A replacement removes only that token's
value: fixed template text, other pieces, identity-derived blocks and static
negatives can still contradict it. Select or revise the relevant base pieces,
palette overrides and negative choices deliberately; no automatic semantic
conflict resolution or identity mutation is implied.

A custom policy may `extends` an existing piece to reuse its text instead of
rewriting it. It keeps its own `kind`, `target`, `mode` and `compatibleStages`
(`target` and `compatibleStages` must be set in the policy itself); it inherits the base `description`
unless it supplies one, in which `{{BASE}}` or a leading `+` adds to the base
text, and its `negatives` are appended to the base's. `includes` is not
allowed, and the resolved piece may contribute only `description` and
`negatives`, so a base with other prompt fields (for example `pose`) is
rejected. For example, to replace an Edit task with an extended existing one:

```json
{
  "id": "edit-custom-cleanup-edit-task",
  "kind": "custom-policy",
  "target": "edit_task",
  "mode": "replace",
  "compatibleStages": ["edit"],
  "extends": "data/art/edits/policies/clear-props-and-extras.json",
  "description": "{{BASE}}; also remove the watermark",
  "negatives": ["watermark"]
}
```

The ordered Edit shell already has explicit positions for the original eight
custom slots. Otherwise the generator inserts the policy immediately after
the single matching token in the positive prompt; its negatives go at the
start of the negative block. If a stage uses a different token for the same
intent, the assembly can explicitly map it:

```json
{
  "customAnchors": {"body": "figure"},
  "components": {
    "custom_body": "data/art/policies/custom/female-edit-custom-background-body.json"
  }
}
```

Here `body` remains the reusable policy target; `figure` names the template's
`{{FIGURE}}` token. Use an alias only when the token actually means the same
thing: motion `BODY`, for example, describes a pose, not necessarily figure
shape. A replacement must never target an unrelated token just to find a
position. An alias cannot override an existing explicit custom slot. Missing,
ambiguous or unsupported anchors, wrong target/stage, multiple replacements
at one anchor, missing pieces and empty replacements stop generation.
Multiple selected append policies at one anchor retain assembly order.

For a later-phase example, the existing
[long-evening-gown assembly](_sets/sovereign-females/female/4_Wardrobe/clothing/gowns/female-clothing-long-evening-gown.json)
has a `WEARING` token. Add the following entry to its existing `components`
to append a one-off refinement without changing the shared gown piece:

```json
"custom_wearing": "Add a delicate embroidered hem."
```

For reuse instead, replace the literal with the path to a `custom-policy`
targeting `wearing` and supporting `clothing`, and select it in the other
compatible assemblies. This example does not change the existing assembly.

| Phase | Existing anchor examples | What to check |
| --- | --- | --- |
| Edit / Prime | `BODY`, `SKIN_EDIT`, `HAIR_POLICY`, `EYE_DETAIL`, `WEARING` | Review identity-derived details and preservation or negative choices. |
| Studies | `VIEW`, `FRAMING`, `HAIR_CHANGE`, `BODY`, `POSE` vary by shell | Motion `BODY` is a movement cue. Many studies preserve the incoming look. |
| Layers | `UNDERLAYER` | The preservation shell fixes face, body, hair and skin in literal text; do not assume an additive change overrides it. |
| Wardrobe / Scenes | `WEARING`, `BACKGROUND`, `KEEP_LINE`, sometimes `MAKEUP_LINE` | Select a compatible anchor and review fixed preservation text and source-image assumptions. |
| Finish | `KEEP_LINE` | Finish shells explicitly preserve the image; use compatible refinements or change the source/contract deliberately. |
| Video | `LOOK`, `SUBJECT`, `TIMELINE`, `WORLD`, `CAMERA`, `CONSTRAINTS` | Separate animation selection below; the still image remains the visual source. |

These are template tokens, not arbitrary JSON attributes. Piece `tags`,
`kind`, IDs and unrendered schema attributes are metadata, not instructions;
a nested attribute or absent token cannot be automatically targeted. Inspect
the selected template and generated prompt rather than assuming a slot exists
or has the same meaning in every phase. Additive and replacement instructions
are not proof that a model will follow them.

The [video example](../animation/_sets/sovereign-females/female/7_Video/poses/female-video-prime-custom.json)
selects `customPolicies` by target, with an optional `customAnchors` mapping,
using the same shared piece format and `compatibleStages: ["video"]`. Current
MiniMax graphs expose only a positive prompt: video custom policies with
nonempty `negatives` are rejected, so express essential exclusions in their
positive descriptions. FireRed can likewise expose only a positive widget;
do not assume negative prompt text reaches it. The video example uses the
explicit placeholder `CHOOSE_PRIME_CUSTOM_IMAGE.png`; select a real finished
image before running. Animation's source summary does not automatically copy
every additive still-policy instruction into video text.

```json
"customPolicies": {
  "camera": "data/art/policies/custom/female-video-custom-camera.json",
  "world": "data/art/policies/custom/female-video-custom-world.json"
}
```

Examples, generated prompts and repository graphs live in version-controlled,
non-ignored paths and may be committed: authored wording is **not private**.
No private overlay, automatic inheritance across
characters, per-render policy picker, deployment or visual acceptance is
implemented. Regenerate a selected assembly with `bin\prompts.cmd PATH`, or
an animation with `bin\videoprompts.cmd PATH`; preview its matching repository
graph with `bin\make.cmd HERO [STAGE] --dry-run` before applying. Workspace
deployment and actual image/video selection are separate gates.

`studio/gesture/` holds independently selectable hand gestures. The ordered
Edit and Alpha reference templates expose an optional `gesture` slot
immediately after the selected pose, plus its negative slot. A card must select a
gesture that agrees with its view, expression and prop-removal policy; these
pieces do not select a whole pose or a manicure.

`studio/figure/` also holds independently selectable generic figure pieces:
the overall frame and neutral bust detail are separate choices. The ordered
Edit and Alpha reference templates can select them through `body` and `bust`;
neither is added to a card implicitly. These pieces do not replace
hero-specific `art.physique` or `figureProfile`. Other templates must support
the selected slot before a card can reuse it; matching `compatibleStages`
alone does not supply a token.
An identity-derived `keyDetails: ["bust"]` is a different source from a
selected `components.bust`: the former promotes the shared identity phrase
into `KEY_BLOCK`, while the latter is an independent piece. Review both
before combining them; conflicting or unintended repeated instructions are
not interchangeable. Use `ownBust` for the selected character's existing
bust field, or `chest` for the existing chest field; these select those fields
without requiring the broader figure. Generation fails if the selected
identity lacks that field. Female custom `0_Edit` assemblies select `ownBust`;
male custom assemblies leave it unselected. Their explicit source-preserving
`components.key_block` values include `{{KEY_BEFORE_BUST}}` to retain the
generated identity detail alongside the existing hair, eye and skin instructions.
Similarly, a body piece that includes identity-derived
`FIGURE` may already contain the identity's bust. `FIGURE_FRAME` derives the
same individual physique and marks without its bust field, so an assembly
can select a separate figure detail without duplicating identity wording.
Both tokens honor `figureProfile` and `keyDetails`; neither is selected
automatically by the ordered templates.
The ordered Edit and Alpha reference shells split identity key details around
an explicitly selected `bust`: hair and any preceding details appear before
it, and eye/skin and following details after it. `KEY_BLOCK` itself remains
available unchanged for existing consumers. A literal `components.key_block`
is not split automatically; select `key_after_bust` explicitly when needed.
Decompose combined manual descriptions into existing figure, pose, camera,
lighting, appearance and wardrobe roles rather than coupling them in one
piece. The [anatomy-note inventory](../../docs/art/prompt-migration-omissions.md#anatomy-note-decomposition-inventory)
tracks the remaining comparison.

| Scope | Folder | Put a piece here when |
| --- | --- | --- |
| core | `wardrobe/`, `cosmetics/`, `backgrounds/` | it works in any theme, or it is the standard D&D fantasy default |
| race | `races/<race>/` | it exists because of anatomy (hair texture, skin, ears, horns) |
| theme | `themes/<group>/<theme>/` | it belongs to a culture or event pack (Greek, Roman, Thanksgiving, ...) |
| hero | `heroes/<group>/<slug>/` | it is one named hero's signature item |

Rules of thumb: theme beats race (a Greek gown is `themes/ancient/greek/` even for a dark elf; the dark elf's skin and hair
live in the race); hero beats everything (a signature weapon stays with its hero); when unsure, start in the narrowest
scope and promote it to core the second time it is reused.

### Realism: realms

How realistic the world looks is chosen by the **realm** (`data/art/realms/`), the `Setting:` line of a scene. `fantasy` is the illustrated high-fantasy default ("a Dungeons & Dragons-style realm"); `fantasy-cinematic`
describes the same fantasy backgrounds as a film still shot on location, with real materials, natural light, subtle magic and bans on cartoon and cel shading; `modern` and `studio` are the other two. A card names its realm with
`components.realm`, a hero with `art.defaultRealm`, a whole group in `_settings/studio.json` `realmByGroup` (Angel Primes uses the cinematic one); a realm piece's `backgroundRealm` says which `backgrounds/` folder its scenes use.
Vocabulary decides the look: "ethereal", "magical", "towering", "floating", "glowing" lean illustrated, "weathered stone", "overcast", "dust", "natural light" lean photographic.
`python tools/art/style_audit.py` ranks the backgrounds, effects and realms by that wording and `--prompts` counts it in the generated prompts. A background that has a realistic twin (the elemental realms have
`grounded/` versions) lets one place be rendered both ways. Keep high-fantasy wording where a card-like look is wanted on purpose; otherwise write what a camera would see and let a glow be a light source.

### Pieces that build on pieces (`extends`)

The scopes above form a hierarchy: a hero's signature item should not re-describe a library item, it should **extend** it. A piece names its base with
`"extends": "data/art/...json"` and then carries only what is different:

```json
{
  "id": "heroes/angel-primes/female/azaline/jewelry/azaline-signature-jewelry",
  "kind": "jewelry",
  "extends": "data/art/wardrobe/jewelry/studio/simple-necklace-and-earrings.json",
  "description": "+, the pendant and the earrings echoing a six-pointed snowflake, each set with a small {{GEM}} gem",
  "compatibleStages": ["armor", "clothing", "showcase", "scene"]
}
```

- A field a piece writes replaces the base's field. In a text field `{{BASE}}` is replaced by the base's text (put it wherever it reads best), and a value
  starting with `+` is the base text followed by the rest (no space is added when the rest starts with `,` `;` `.` or `:`, so `+, with ...` continues the base's sentence).
- `negatives` are the base's plus the piece's own; every other field (`compatibleStages`, tags...) is inherited unless set.
- A base may extend another base (a chain). A missing base, a different `kind` or a cycle is a validator error, and `{{BASE}}` without `extends` is rejected.
- Change the base and every piece built on it follows; `art_refs.py where-used` and `move` see `extends` paths like any other reference.
- Repeated inline sentences, poses and expressions are pulled into pieces by `tools/art/extract_literals.py` (preview first; a refactor must leave the prompts byte-identical).
  A pose or expression piece is small: kind `pose` needs only `pose`, kind `expression` only `expression` (shared ones live in `motion/scene/` and `motion/expressions/scene/`, a hero's own beside her).
- **Every pose has one home (December 31).** No card, base-set recipe row or card field writes pose text inline any more; the ComfyUI pose picker
  can only offer what lives in a motion folder (`tools/prompts/build_slot_choices.py`). Where a pose goes:
  - used by several heroes: `motion/scene/<series>/`, the series being the cards' folder (`story`, `realm`, `glamour`) or the
    `_settings/scene-recipes.json` section (`duty`, `quiet`, `domain`, `craft`); recipe rows point at the piece (`"pose": "data/art/motion/scene/duty/duty-vigil.json"`);
  - used by one hero: `heroes/<group>/[<division>/]<slug>/motion/<slug>-<scene>.json`;
  - a theme's poses stay in the theme's `motion/`.
  File stems are the picker's ids, so they must be unique across every motion folder (the catalogue builder fails otherwise).
  Pose text is written for women like the rest of the library; a male hero's prompt gets he/his/him at generation.
  Only text that holds a fill token (the realm `nightfall` row's `{mat}`) stays inline. Move new inline text with
  `python tools/art/extract_literals.py --slot pose --min-uses 1` (preview, then `--apply`) and prove it with unchanged `prompts/`.

**Frames: one wording, many heroes.** When several heroes have the same piece with only a few values different (the ten sisters' celestial armor), write the shared wording once as a *frame* with named gaps
and let each hero fill the gaps. The frame is a normal piece whose text holds `[[SLOT]]` markers; a piece extends it and supplies `vars`:

```json
{
  "id": "heroes/drakn-sisters/draknava/armor/celestial-plate-armor",
  "kind": "wearing",
  "name": "Celestial armor",
  "extends": "data/art/wardrobe/armor/celestial/frame/celestial-plate-armor.json",
  "varsFrom": "data/art/heroes/drakn-sisters/draknava/armor/celestial-design.json"
}
```

`varsFrom` points at a `kind: "design"` file that holds only `vars` (`METAL_NAME`, `BREAST`, `HIP`, `ENGRAVING`, `GEM` ...), so the four celestial pieces of a hero share one set of values and a hero's look is
edited in one place; a piece's own `vars` win over the design's. Every slot must be filled and every `vars` key must fill a slot (the validator checks both). Fixes to the frame reach all ten heroes.

**Sets: real pieces, composed (`includes`).** A card slot holds one piece, so a jewellery look used to be one pasted sentence ("a necklace, matching earrings and rings"). Write each item as its own piece (one ring, one pair of earrings, one pendant, one belly ring)
and let a *set* name them: `"includes": ["data/art/wardrobe/jewelry/necklaces/pendant-necklace.json", "data/art/wardrobe/jewelry/earrings/gem-stud-earrings.json", ...]` in place of a description. The set's text is theirs joined with a semicolon,
so the slot, the template and every tool still see one piece, but an edit to a ring reaches every set that includes it, and a hero's own ring can `extend` the library ring. Included pieces must be the same `kind` as the set (the validator checks that, and that they exist).
Items use the palette tokens (`{{METAL}}`, `{{GEM}}`, `{{PRIMARY}}`) instead of a fixed metal, so one earring is gold on one hero and silver on the next. The library has 31 such pieces (rings, earrings, necklaces, bracelets, belly rings, anklets) and four sets
(`jewelry/sets/classic-gem-set`, `pearl-set`, `skull-set`, `fine-chain-set`); the older bundled pieces stay until a card is moved over, and `library_audit.py` lists them under SHORTCUTS.

**Signature items for the angels.** Every angel owns a signature weapon, armor, gown (or attire), circlet and jewelry plus an elemental drift under
`heroes/angel-primes/<division>/<slug>/<kind>/`, each extending a library piece and adding the angel's element motif and an alignment tone (pristine for the
lawful ranks, tattered for the fallen). The angel's showcases and scenes use them, the same way each Drakn sister
has her own pieces. To write one by hand, add the file next to the angel and point a card slot at it.

**Theme first, not kind first.** A themed deck is one unit (outfit, jewelry, makeup, hair, background): putting
`themes/ancient/greek/` on the outside means one folder to add, version, ship or retire (an event pack like Thanksgiving is
switched on for a period and then removed), and a tool can list "everything in this theme". Kind-first
(`wardrobe/armor/roman/`) would scatter one theme across a dozen folders.

**Kinds** (folder under a scope, token slot a card fills):

| Kind folder | Slot | Notes |
| --- | --- | --- |
| `wardrobe/armor`, `wardrobe/clothing` | `wearing` | body garment; armor families by material (plate, leather, mail, robes) |
| `wardrobe/headwear` | `headwear` | optional line: omitted when a card sets none |
| `wardrobe/jewelry`, `accessories`, `footwear`, `capes` | `jewelry`, `legs_feet`, `back`, ... | |
| `wardrobe/weapons`, `wardrobe/props` | `holding` | weapons vs held non-weapons (book, harp, cornucopia) |
| `wardrobe/swimwear` | `underlayer` | what the A-pose wears |
| `wardrobe/effects` | `effects`, `eye_effect` | |
| `cosmetics/makeup` | `makeup` | replaces the default studio face-styling line; optional line in scenes |
| `races/*/cosmetics/hair`, `themes/*/*/cosmetics/hair` | `component` on a hair card | |
| `backgrounds/<realm>/` | `background` | realm folder is mandatory (fantasy, modern, studio); dragon lairs live in `backgrounds/fantasy/lairs/` |
| `reference/<subject>/` | source-relative slots | preservation or adaptation of an incoming image, independently selectable across stages |
| `studio/framing`, `lighting`, `photography`, `figure` | camera, lighting, photo style, body | independent reusable instructions; a template must expose the selected slot |
| `heroes/<group>/<slug>/backgrounds/fantasy/<family>/` | `background` | a hero's own signature, throne (glamour), casting and evening settings; one scene = one unique background |
| `hoards/` | `hoard` | what a dragon has collected (`{{HOARD}}` in the lair template) |

**A theme manifest** (`themes/<group>/<theme>/theme.json`, `type`: `culture` or `event`) names the pack. A theme's pieces use
`{{PRIMARY}}` / `{{ACCENT_SOFT}}` so each hero renders them in her own colours; an event that needs its own season
palette sets `overrides.palette` on the card (see `drakniya-scene-thanksgiving.json`).

**Piece ids equal their paths** under `wardrobe/`, `cosmetics/` and `themes/` (validator-enforced), so a move can never
leave a stale id. To move or rename a piece safely use the reference-aware tool, never plain `mv`:

```bash
python tools/art/art_refs.py where-used wardrobe/weapons/swords/greatsword
python tools/art/art_refs.py move wardrobe/footwear/boots/combat-boots wardrobe/footwear/boots/knee/combat-boots --dry-run
```

A pure move must leave every generated prompt byte-identical; regenerate and check `git status prompts/`.

**Optional template lines.** A template line starting with `?` (e.g. `?Headwear: {{HEADWEAR}}.`) is printed only when
every token in it has a value, so slots like headwear or makeup cost nothing for cards that do not use them.

## Keeping folders browsable

A folder that grows past about 20 files gets sub-folders by a natural facet, so a person scans a handful of names instead of an alphabetical wall. Group by something already on the piece (a tag, its type, its mood), name the groups for what a person would look for, and regroup with `python tools/art/art_refs.py regroup <map.json>` so every path reference and id follows. A pure regroup must leave every generated prompt byte-identical.

| Folder | Grouped by | Groups |
| --- | --- | --- |
| `themes/` | region or kind of world | `ancient`, `northern`, `eastern`, `southern`, `western`, `seasonal`, `adventure` |
| `wardrobe/swimwear/` | what the piece is (its tags, as the A-pose underlayer families) | `bikini`, `lingerie`, `athletic`, `one-piece`, `backless`, `trunks` |
| `motion/expressions/` | mood | `studio`, `glamour`, `composed`, `intense`, `playful` |

Next candidates as they grow: `wardrobe/clothing/sets`, `dresses` and `gowns` (20-31 files each), `wardrobe/footwear/boots`, `races/human/cosmetics/hair/down`. A new theme goes into an existing group (or a new one when none fits); a new race gets its own folder under `races/`.

## Library map: what exists, where the gaps are

The core library is the D&D mass every theme and hero draws on; themes sit on top of it. Counts are pieces on disk (Oct 2026).

| Area | Now | Gap and where it lands |
| --- | --- | --- |
| `themes/` (packs) | 26 in 7 groups: ancient (greek, roman, egyptian, aztec), northern (norse, celtic, danish), eastern (samurai, ninja, steppe, imperial-dynasty), southern (arabian-nights, savanna-kingdoms, tropical-isles), western (frontier, chivalry) | each group is the place to add the next pack of its kind |
| `themes/` (events and genres) | seasonal (halloween, christmas, spring, autumn, thanksgiving, summer-solstice, **midwinter-festival**), adventure (pirate, alchemist, peasant, eclipse, **siege-defense**, **victory-feast**), **ceremony** (**coronation**, **masquerade-ball**); 31 packs in all | each new pack: gown, male outfit, crown or mask, jewelry set, makeup, two backgrounds. Next: valentine, lunar new year, slavic winter, fey court, gaslamp, circus, jungle explorer |
| `realms/` | 17: fantasy, fantasy-cinematic, **fantasy-gothic**, **fantasy-pastoral**, modern, studio, and **eleven realistic element homelands** (`<element>-lands`: red-rock canyonlands, ashen volcanic badlands, tidal coast and reefs, glacial highlands, windswept highlands, storm plains, ancient greenwood, mangrove bayou, radiant uplands, fogbound moors and crypts, meridian highlands) | each sets a place's light, weather, materials and palette; next: noir city, historic, desert, storm |
| `backgrounds/fantasy/` | 27 families, 104 pieces (3-10 per family; `lairs` 10), plus **`country/<element>/`** (5 realistic homeland environments per element, tagged by role) and **`haunts/<class>/`** (3 per class) | more variety inside a family as scenes need it; modern and studio realms are separate |
| `wardrobe/armor/` | 97 pieces across the class and material families (bone, bronze, ceremonial, crystal, hide and runic each grew by 3, and the angel cards now spread across them) | per-class sets as bound heroes and units need them; padded, shadow and wood are still 2-3 pieces |
| `wardrobe/clothing/` | gowns 21, dresses 24, sets 43, **robes 16** (was 1: the 11 female angels all wore `silk-robe`; now 15 fabric-and-cut robes, matched to each angel's element) | more robe families when a theme needs them (monastic, desert, court); the lounge robes (silk, satin kimono, terry, peignoir) are the glamour ones |
| `wardrobe/jewelry/`, `headwear/`, `accessories/`, `capes/` | 62, 24, 15 and 14 pieces (jewelry was 22: now 31 atomic items and nine sets that compose them; the angel editorial, glamour and city-street showcases wear an occasion set in their own metal and gem) | the older jewelry pieces are shortcuts (bundles, `matching-...` stand-ins, a hard-coded gold or silver): replace them with the real pieces as cards are moved over. Thin: `bracelets`, `earrings`, `circlets`, `hats`, `hoods` (3 each) |
| `cosmetics/` | highlights 20, **makeup 50** (was 3): natural, glam, bold, dramatic, retro, editorial, eyes, lips and brows looks in palette tokens (glass skin, siren and fox eyes, chrome lids, blurred lips, laminated brows ...); the female angels' occasion showcases each wear one | more looks as trends move; one lip and nail colour per identity (no per-outfit colour); only showcase and scene templates render makeup |
| `backgrounds/modern/` | 32 pieces: `coast` 8, `resort` 7, `rural` 8, `interior` 5, `urban` 4 (was 14; every angel shared one beach, one pool and one garden) | `urban` and `interior` are next if the daily-photo set needs more city and indoor settings |
| `motion/` | 151 pieces (was 100; inline poses moved in December 31, 65 of them in `motion/scene/<series>/`); `gaze` 3, `expressions/playful` 3 | `expressions/scene` and `expressions/studio` (10 pieces) are unused |
| `wardrobe/weapons/` | 45 pieces in 13 families (`staves` 8 and `wands` 7, up from 2 and 1, matched to the angels' elements) | two-handed swords and maces, spears; held items live in `props/` |
| `wardrobe/props/` | 28 pieces (instruments, holy symbols, orbs, reagent kits, lanterns, banners, books ...) | grow with scenes |
| `races/` | 8 race pieces (`races/<race>/race.json`: human, high, wood and dark elf, orc, dwarf, celestial, barbarian) plus human hair (46) | not yet wired into the templates; planned `{{RACE}}` slot in the Figure line for bound heroes and non-human units; per-race hair when needed |
| creatures | 10 elder dragons, hoards and lairs | pets are covered by card art (below); summoned beasts and elementals as `creatures/<kind>/` when a card needs hand-directed art |
| card art (units, pets, buildings, tactics, equipment, workers) | all 174 gameplay cards, mechanical: `cards/sovereign-dawn.json` (style, element palette and effect, category framing); the 174 source cards were scaffolded once (the one-time scaffolder was retired December 7, 2026); prompts in `prompts/sovereign-dawn/<Category>/` | prompts use only each card's name, element and lore, so they are first drafts; give a card hand-directed art by adding a richer identity and template for that category |
| brand and title | `brand/sovereign-territories.json`, 16 art cards (key art, plates, title, logo, icons) and 2 videos | render and review |
| theme gear for bounds and dragons | theme pieces read as female sister outfits | a theme pack also needs male pieces for the bound heroes (tagged `male`) and a `dragons/` folder (barding, horn caps, banners, theme lairs) so one theme can serve 10 sisters, 10 bounds and 10 dragons; not started |

**Measure the gaps, do not guess them:** `python tools/art/library_audit.py` (or `bin\library-audit.cmd`; `--scope wardrobe`, `--unused`, `--thin 2`) walks every library folder and reports three things.
**Over-used:** one piece does most of a folder's work for many heroes (everyone in the same robe), a sign the folder needs more variation. Sharing that is on purpose (a studio default, every sister in one base robe for a unified picture) goes in `data/art/_settings/library-audit.json` under `intentional`, with the reason, and is then shown as intentional, not as a gap.
**Thin:** few pieces and not over-used yet, so growth candidates for when a scene needs them. **Shortcuts:** pieces that paste several items into one sentence or hard-code a metal, to be replaced by real pieces and a set. Unused pieces are information only (`--unused`): pieces are written ahead of the scenes that need them.
Identity trees, themes and the per-set card folders (sister, angel and later bound sets) are left out; they are authored per character, not drawn from. New library folders are picked up automatically.

Video effect pieces live in `data/animation/motions/`: `ambient/` (snow, rain, mist, embers, fireflies, petals, leaves, sparkles, candlelight, banners, aurora ...), `elements/` (one surge per element) and `themes/<theme>/` (tree lights, bats, runes, sea spray ...). A video card combines a theme piece, an element piece and an ambient piece, so a new scene video needs no new text.

## Card and output folders: families

A card is filed under the **pipeline phase** its work belongs to and a **family** below it. Its prompt and rendered images use the
same folders, so the card source, the prompts and ComfyUI read the same way and a folder holds only closely related work. The phase and
family come from the card itself (`tools/generators/art_layout.py`, enforced by the validator), never from a hand-typed folder:

```text
data/art/_sets/<group>/<slug>/<phase>/<family>/<artId>.json
prompts/<group>/<Hero>/<phase>/<family>/<Hero>_<Stage>_<Name>.txt
ComfyUI output: <group>/<Hero>/<phase>/<family>/<Hero>_<Engine>_<Stage>_<Name>_00001_.png   (workflows in a workspace sit in the same folders)
```

The phases (`art_layout.phase_path`, inverse `parse_dirs`), hero first: optional `0_Edit` (`cleanup`, `background`, `enhance`, `full`, `deluxe`), `1_Alpha` (`1_Prime`, `2_Bare`, `3_Footwear`, `4_Outfits`), `2_Studies` (`head`,
`hair`, `body`, `motions`), `3_Layers` (the underlayer types), `4_Wardrobe` (`clothing`, `armor`, `showcase`), `5_Scenes`, `6_Finish` (`polish`, `final`) and
`7_Video`. Motion studies can use a selected image from any phase. Brand and mass card art (`brand/<family>`, `<Category>/card`) have no phases and keep their
stage folder. A card's `stage` field still names its kind of work (`edit`, `pose`, `scene`, `alpha`); the table below is by stage, with the families each one uses.

| Stage | Families | Notes |
| --- | --- | --- |
| edit | `cleanup`, `background`, `enhance`, `full` (family derived from the `edit_task` piece's tags) | Optional task-based source editing. Generic Female Cleanup, Background, Enhance and Full include ordered, component-selected adaptations; Deluxe remains a separately gated pilot. Workflow regeneration, rendering and visual acceptance are separate gates. |
| scene (sisters) | `signature` (signature, shiny, holo, lineup), `glamour` (glamour, test, elegant casting, evening, robe), `story` (dawn, battle, bond), `themes` | A shiny or holo card sits beside its signature card. Other groups keep scenes flat. |
| alpha | `[]` (`1_Prime`), `prime/ordered`, `bare`, `base` and `neutral` (`2_Bare`), `footwear/<type>` (`3_Footwear`), `outfits` (`4_Outfits`, with wardrobe families) | First-shot and ordered Prime variants use the original photo. Bare Base and Bare Neutral use `2_Bare/base` and `2_Bare/neutral`, with matching `bare-base` and `bare-neutral` source IDs and `BareBase` and `BareNeutral` prompt basenames; Bare preservation lives in `2_Bare/preserve`. Footwear uses `3_Footwear/<kind>`, one of `barefoot`, `heels`, `boots`, `flats` or `sandals` (`art_layout.FOOTWEAR_KINDS`). Celestial outfits group under `celestial/core`, `plate`, `platefitted`, `suit` or `covered`. `Alpha_4_Outfits_Celestial<Name>` edits retain Prime input; generic outfit adaptations use photo input. Legacy Prime outfit prompts and reference bindings remain at their existing paths pending a coordinated transition. |
| poses | views; underlayer tests by piece type: `base` (neutral skin-tone layer), `backless`, `lingerie`, `athletic`, `one-piece`, `bikini`, `swimwear` | Fed the Bare image, never the photo. The type is read from the underlayer piece's tags. Dragons, bound heroes and the Angel Primes keep their X Pose at the root until they get an Alpha chain. |
| head | golden head at the root; `views`; `closeups` (framing and expressions) | |
| clothing | `dresses`, `gowns`, `sets` for library pieces; a sister's own pieces stay in the stage folder | |
| armor | `wardrobe` for library armor; a hero's own and celestial armor stay in the stage folder | |
| showcase | `celestial` (celestial armor), `elemental` (casting, dance, calling, mirror spirit), `studio` (armor stand, runway), `editorial` (fashion shots on studio backdrops, no magic), `photo/<mood>` (glamour, romantic, daily: real-world locations) | Rules live in `showcase_family()` in `art_layout.py`; real-world shots use `showcase-photo-human.txt`, modern-realm locations and `studio/shots/*` framings. |
| motion, hair | their own families | Motion and hair already carry families. |
| video | mirrors the picture it animates (`signature`, `glamour`, `story`, `poses`) | |

The output folder also starts with the set, so `Draknara/` and `Drakness/` sit under `drakn-sisters/` and a later set (bound heroes,
dragons) never mixes with them.

A folder only exists to group related cards; one-card groups stay flat. Workflow file names stay flat; the SaveImage prefix (the output folder) is the prompt's
folder, so the cards, prompts and render folders stay aligned.

## Angel Primes: the clean test bed

Twenty angels (ten female, ten male, all human, no gameplay card, `testBed: true`) are the place to try new things before they touch the Drakn sisters: themes, backgrounds,
creatures, clothing, weapons, motions. Only what works is pulled into the Drakn workspaces, so those stay small and Drakness stops being the test-everything hero. No historical
angel is used by name; each character echoes a tradition (`profile.inspiredBy`). They sit on a good-to-evil spectrum (`profile.alignmentRank`, 1 purest good, 10 fully fallen), one
female and one male per element in each of ten pairs, and each has a bonded pet that is never a dragon (`data/art/pets/angel-primes/`, schema `pet-identity.schema.json`).
Each angel's `profile.class` (optional in the schema) records a proposed class that counters the class of the same-element rival; the
[Angel codex](../../docs/codex/heroes/angel_primes_codex.md#classes) holds the table, and `audit codex` checks the two agree.

| Rank | Element | Family | Alignment | Female (pet) | Male (pet) |
| --- | --- | --- | --- | --- | --- |
| 1 | Light | Solspire | Radiant (pure good) | Seraphine (Lumen, fairy) | Auriel (Solaris, lion) |
| 2 | Water | Tidehollow | Merciful (good) | Ravaelle (Pearl, swan) | Zadriel (Marlo, otter) |
| 3 | Grass | Verdane | Gentle (good) | Haniya (Bloom, fawn) | Verael (Bramble, bear) |
| 4 | Wind | Skyharrow | Free-spirited (good) | Gavrielle (Zephyra, pegasus foal) | Elarion (Gale, gyrfalcon) |
| 5 | Earth | Stonehaven | Steadfast (lawful good) | Sandalyn (Cairn, mountain ram) | Baracel (Eldrin, ancient tortoise) |
| 6 | Lightning | Stormcrown | Stern (lawful neutral) | Remiah (Spark, fox) | Judiel (Thunder, wolf) |
| 7 | Ice | Rimeward | Cold (true neutral) | Azaline (Hoarfrost, snow leopard) | Metrael (Quill, snowy owl) |
| 8 | Fire | Cinderfane | Zealous (chaotic neutral) | Camaris (Cinder, firebird) | Urael (Ember, war-stallion) |
| 9 | Poison | Nightshade | Corrupt (chaotic evil) | Sammara (Viridia, viper) | Vexiel (Sting, scorpion) |
| 10 | Darkness | Duskfall | Fallen (evil) | Nyxene (Shade, panther) | Luzariel (Corvin, raven) |

An eleventh pair stands beside the ten: **Angelica and Angelo** (family Prime, element Neutral, Balanced (neutral good), rank 5; pets Plume, a dove, and Ward, a hound; realm `meridian-vale-realm`). A kit may set `rotation`
(an integer) to take its own slice of each library pool; without it the pool slice is `alignmentRank - 1`, so a pair sharing a rank would repeat another pair's picks.

**One tree, with divisions.** Angel Primes is the test bed for a whole deck, so its work is filed below a division folder, the same in every layer
(`data/art/_settings/groups.json` lists them: `female` and `male` for heroes, then `pets`, `units`, `buildings`, `equipment`, `tactics`, `workers`, the Sovereign Dawn card categories):
`heroes/angel-primes/female/seraphine.json`, `_sets/angel-primes/female/seraphine/<phase>/...`, `prompts/angel-primes/female/Seraphine/<phase>/...`, and in ComfyUI
`female/Seraphine/<phase>/...` in the Angel Primes workspace. A pair shares a family name; only Angelica and Angelo have the family name Prime (their art files use the first name like every other angel: `angelica`, `angelo`). The scaffolders take the division
from the identity path (`--division` on the older ones), and the validator rejects a card outside a division of its group.

**How this lines up with Sovereign Dawn.** `data/cards/sovereign-dawn/` has eight categories (heroes 35, units 108, buildings 20, equipment 14, tactics 12, pets 10,
workers 10, dragons 10), so the divisions use the same names, with heroes split by their card's `sex`. The mass card art for those cards
(`_sets/sovereign-dawn/<category>/card/`, `prompts/sovereign-dawn/<Category>/card/`) is flat first-draft art, one folder per category, and stays as it is; a test-bed
building or unit is filed as `buildings/<Name>/<phase>/...`, one folder per item, because it is worked through the phases like a hero. Dragons stay in `elder-dragons`.

What each angel has, and where it lives:

| Piece | File |
| --- | --- |
| Look (physique with her or his own build and bust line, wardrobe colour scheme, hair style, `profile`) | `heroes/angel-primes/<division>/<slug>.json` (eyes, hair colour and skin stay adaptive: the reference photo's own likeness is enhanced) |
| Wings (`back` slot) and the pet beside the angel (`companion` slot) | `heroes/angel-primes/<division>/<slug>/wings/`, `heroes/angel-primes/<division>/<slug>/companion/` |
| The pet itself (look, temperament, scene placement; `bondedTo` and `profile.pet` link both ways) | `pets/angel-primes/<pet>.json` |

Each angel's set follows a standard Drakn sister (Draknava) with Drakness's library breadth spread across the twenty. The core is the Alpha chain (Prime, Bare Figure; the female angels add Bare Chest, Barefoot and Heels, the males have no Barefoot or Heels step), the head, the
underlayers, outfits, armor, motions and the signature scene with wings, an element effect, the pet and an element realm; the rest is **rotated by alignment rank** so ten angels sweep each
library family instead of repeating one set. The shared cards come from the base sets (`_base_sets/human`, `female` or `male`, and `angel-primes`) through each angel's `_hero.json`; the rotated picks are committed in the angel's own folder (the scaffolds that first wrote them were retired on December 23, 2026):

| Phase | Every angel | Female angels also |
| --- | --- | --- |
| 1_Alpha | Prime, Bare Figure | Bare Chest, Barefoot, Heels, 4 covering and 4 celestial experiments (the celestial pieces are shared: `wardrobe/armor/celestial/angelic-*`) |
| 2_Studies | 6 body views, 8 head views, 6 close-ups and expressions, 8 of the 46 hairstyles | hair cards for the theme packs |
| 3_Layers | a rotating mix of underlayers (males: only the male swimwear) | the 5 skin-base variants and bikini, lingerie, one-piece, backless and athletic tests |
| 4_Wardrobe | the kit's clothing and armor | about 17 more outfits and 12 more armors from the library, a studio card per theme, and the showcases (celestial 4, editorial 7, elemental 4, studio 2, photo 13) |
| 5_Scenes | the signature scene | glamour, enchanted evening (staged too), elegant casting, robe, battle, bond (in her element's lair), the dawn, and six theme packs each as a complete and a staged scene |
| 2_Studies/motions, 6_Finish, 7_Video | 10-12 motion studies, the polish and final skeletons, signature video | the dawn and a theme video |

That is about 177 cards for a female angel and about 50 for a male (Phase A: every phase that needs no male wardrobe). Only pieces not tagged male reach a female angel, and only pieces tagged male or unisex reach a male one, so
the male wardrobe, showcases, theme outfits and scenes wait for a male wardrobe pack (the library has only 24 male-tagged pieces and no male theme outfits). `library_audit.py` reports thin and over-used library folders (`--unused` lists pieces no card uses). Scenes use the sisters' folders (`5_Scenes/signature`, `glamour`, `story`, `themes`) and the angels have no card, so no shiny or holo editions. Then
`gen_prompt.py --group angel-primes`, `comfy_workflows.py make --create --group angel-primes` and `deploy --group angel-primes`.
Generic Female and Male use the regular prompt generator with their own
groups. The set lists `human`; the matching `female` or `male` base takes
precedence at the same recipe path. A hero file wins over both. Keep only
exceptions and unshared cards there, not copies of the expanded sources.
Female retains six Edit showcases, Prime Custom and non-Prime heels;
both heroes keep stages 4-6 locally.
Angelica and Angelo (`angelica`, `angelo`) are the older pair: their wardrobe, layers and scenes stay hand-picked, but
they have the same Phase 1 and Phase 2 as every other angel: the Alpha chain (1_Prime, 2_Bare, and for Angelica 4_Outfits/celestial and 3_Footwear with Barefoot and Heels), the head, view and body studies and the hair
studies. Their pastel look is `art.defaultUnderlayer` in the identity, so the Prime A-pose wears it, and the A-pose template's `Footwear:` line gives the feet, as for every other swimwear piece (barefoot in the A-pose, heels only in the Heels step;
it used to carry its heels inside the text, then a nested `{{FOOTWEAR}}` tail). The old single `X_Pose` card was retired; the pastel look stays as a layer test (`3_Layers/bikini/angelica-layer-angelic-pastel-bikini`).

**Cross-set parity (November 2026 audit).** The sets were audited per phase and the gaps filled add-only from existing cards and library pieces, recoloured by each
hero's identity (no curated wardrobe was copied wholesale). Every female hero has the core 12 hairstyles. The Sisters have Drakness's motion studies and her athletic,
bikini, lingerie and one-piece layer tests. The male angels share Angelo's swimwear and athletic core and have 7 showcases each (5 photo, 2 editorial) built from
library pieces; male photo showcases use the shared `4_Wardrobe/showcase-photo-human.txt`, whose "her" the generator turns into
"his"/"him" for a male hero (the male copy was merged into it on December 30). The generic Female and Male sets
received Angelica's and Angelo's portable motions, layers, armor, clothing, showcases, final and polish cards. The four `modern` scenes reach every set, the
Sisters included. Every non-staged theme, character, story, glamour, realm and modern scene has a video card. Drakn Bound and Elder Dragons are not on the current
path and were not expanded.

**Two tracks: in-world and behind the scenes.** Every set supports both stories: the hero in their element (themes, realms, signature scenes) and a modern
behind-the-scenes (BTS) track showing the production behind the art, for public posts. BTS reuses the hero's signature costume (from the `*-scene-lineup` card, or
the first `4_Wardrobe` armor) with `realms/backstage.json` and the `backgrounds/modern/backstage/` sets: makeup vanity, fitting room, film set, green screen and photo
shoot. Per hero it adds five `5_Scenes/backstage` scenes, two `4_Wardrobe/showcase/backstage` showcases (a wardrobe test in one of the hero's outfits, an off-duty
look in street clothes) and a `7_Video/backstage` candid video per scene (motions `candid/check-the-fit`, `candid/hold-then-cut`, `candid/break-pose-laugh`, etc.).
Wings and props are described as practical rigs and magic is excluded. `art_layout` files them under the `backstage` family. Alpha, Studies, Layers and Finish stay
context-neutral: they build the identity references both tracks start from.

**Sovereign Females: the Model Portfolio.** The generic Female is not a character; her set is a testing ground for identities before they are assigned to a
card. Its theme is a model's portfolio: the same identity shot in many looks, places and life moments, mostly in fitted, flattering outfits that show the whole
figure. Portfolio cards are built only from reusable library pieces and recoloured per card with `overrides.palette`. They are grouped by family:

| Family | Folder | Examples |
| --- | --- | --- |
| Photo showcases (posed outfit checks) | `4_Wardrobe/showcase/photo/<mood>` | moods `fashion`, `fitness`, `travel`, `work` (news anchor, maid, waitress, flight attendant), `evening` (date night, ballroom, casino) |
| `modern`, `life` scenes | `5_Scenes/modern`, `5_Scenes/life` | runway, morning coffee, park, lakeside, beach; wedding, graduation, birthday, New Year's Eve, moving day |
| `world` scenes | `5_Scenes/world` | the New Seven Wonders, Giza, Paris, Santorini, a Maldives lagoon, Rio carnival, an alpine summit |
| `nightlife` scenes | `5_Scenes/nightlife` | candlelit dinner, rooftop cocktails, salsa, nightclub, masquerade ball, casino, jazz singer, hotel suite |
| `work` scenes | `5_Scenes/work` | news anchor, corner office, diner, parlour maid, cabin crew, fashion designer, cover shoot, race day |
| `genre` scenes | `5_Scenes/genre` | superhero, space, underwater, cyberpunk, 1920s, western, noir, action, jungle, pirate, fairy tale |

Every scene has a `7_Video/<family>` video. Genre scenes use `realms/genre.json` and `backgrounds/genre/` (a fourth background realm next to fantasy, modern and
studio, never canon). Real-world scenes use `realms/modern.json`. The reusable pieces include occupational and costume outfits (`wardrobe/clothing/costumes/`),
everyday props (`wardrobe/props/modern/`: latte cup, wine glass, champagne flute, serving tray, microphone), the gala and coin jewelry sets, `headwear/hats/`
and makeup from `cosmetics/makeup/`. Any set can reuse them. `art_layout` derives the folder from the scene id prefix (`<hero>-scene-<family>-<name>`).

**Bust and contour.** Every female hero (sister or angel) is built with a full, firm, lifted bust and a crisp cleavage in the Alpha images, so clothing and armor have something to follow:
the shared `bustKey` in `_settings/phrases.json` for the Prime, the hero's own `bust` line for the Bare step (`ownBust` in `keyDetails`). Outfit, armor, showcase and scene prompts also carry
the body contour line (`wardrobe/effects/contour/fitted-contour`, `armor-contour`, `sheer-contour`; `-male` variants for male heroes), which tells the model to follow and support the bust,
waist and hips unless a card opts out with `components.body_contour: "off"` or names another piece.
The contour pieces carry the reusable body reveal (bare cleavage or chest through any opening); garment descriptions state only their own cut (deep V, plunge, open front).

## Where rendered images live (convention)

The source card's path is the identity of an image. Its folder and file name decide the prompt, the workflow and the
render prefix (`tools/generators/source_naming.py`); a chosen PNG belongs under `assets/art/` along its source path,
so the image path is derived, not stored; a tool (or the validator, later) can check that
it exists, and Unity import can mirror the folder. Large binaries should use Git LFS or external storage. Still to
decide (STATUS C1): how the gameplay card's `portraitAsset` / `fullArtAsset` fields point at these.
The `finals` lifecycle that copied chosen renders here and replayed their settings was retired on December 7, 2026 ([workflows/README.md](../../workflows/README.md#retired-candidates-and-finals-zz_candidates-zz_final)); render selection belongs to the future execution plan.

## Directory map

```text
data/art/
├── _templates/                     Stage templates — static scaffolding, {{TOKEN}} placeholders. Layout and rules: _templates/README.md
│   └── heroes/                     Archetype: humanoid, in stage folders 1_Alpha, 2_Studies, 4_Wardrobe, 5_Scenes, 6_Finish
│                                   (pose-female-human.txt, pose-male-human.txt,
│                                   pose-view-human.txt (turnaround from the A-pose),
│                                   head-human.txt (any angle/framing/expression), hair-human.txt,
│                                   motion-human.txt, wardrobe-human.txt (clothing and armor),
│                                   scene-staged-human.txt, scene-complete-human.txt
│                                   (optional Companion and eye-effect lines; glamour via
│                                   components.photo_style; martial heroes set eye_effect "off"),
│                                   scene-minimal-human.txt). Naming: `<stage>-<archetype>.txt`;
│                                   a STUDIO stage (grey backdrop) is any non-scene stage, a SCENE adds a
│                                   realm, background and effects.
│   └── dragons/                    ✅ Archetype: Elder Dragon (pose-dragon.txt, head-dragon.txt) —
│                                   text-to-image, NOT img2img (no incoming reference to edit;
│                                   a dragon is generated entirely from its own description).
│
├── _sets/                          ASSEMBLY: one folder per GROUP, same name as its definitions-
│   │                               layer twin below — the recipe .json files that actually
│   │                               generate prompts. Testing/working folders; which real card
│   │                               series (if any) consumes a group's output is tracked on the
│   │                               data/cards/ side, not here.
│   ├── drakn-sisters/              ✅ 101 cards (10 heroes × pose/head, 44 hair + 25 motion + 2
│   │   └── <slug>/<phase>/<family>/*.json    armor + 1 clothing for Drakness; all 10 now have a
│   │                               signature scene — 3 bespoke [Drakness/Draknora/Drakneta],
│   │                               7 first-pass minimal reusing proven wardrobe defaults)
│   ├── angel-primes/                ✅ the clean test bed: 20 angels (see "Angel Primes" below) plus Angelo and Angelica
│   │   └── <slug>/<phase>/<family>/*.json
│   ├── drakn-bound/                ✅ 40 cards (10 male heroes × pose/head/armor/scene) — each now
│   │   └── <slug>/<stage>/*.json   has its OWN signature weapon (heroes/drakn-bound/<slug>/weapons/),
│   │                               not just the shared archetype-group default
│   └── elder-dragons/              ✅ 20 cards (10 dragons × pose/head) — text-to-image only, no
│       └── <slug>/<stage>/*.json   scene stage yet (dragons aren't humanoid, no outfit/companion
│                                   concept applies to them the way it does a hero)
│
├── heroes/                         CATEGORY: humanoid hero definitions, grouped by roster.
│   ├── drakn-sisters/              ✅ GROUP: the 10 Thorne sisters (an actual Sovereign Dawn roster).
│   │   ├── <slug>-thorne.json      art identity (palette/physique); links to its card by cardId
│   │   ├── drakness/               ✅ hero-SIGNATURE pieces: armor/ (bone, iridescent, raven),
│   │   │                           clothing/, weapons/, effects/
│   │   └── draknora/               ✅ hero-SIGNATURE pieces: armor/, weapons/, effects/, and her
│   │                               first companion/ piece (pyraxis-flight.json)
│   ├── drakn-bound/                ✅ GROUP: the 10 male heroes bound to the sisters in the story.
│   │   └── <slug>.json             art identity (palette/physique, male build/chest/waist/legs schema),
│   │                               linked to its card by cardId — first-pass invented palettes, no
│   │                               archived source material.
│   └── angel-primes/               ✅ GROUP: the 20 Angel Primes (testBed: true, no card) plus the older Angelo Prime / Angelica Prime
│       └── <slug>.json             heroes (testBed: true, no card), not part of any real card series.
│
├── races/                          🔶 CATEGORY: shared by every hero/NPC of a race — narrower than
│   │                               wardrobe, not locked to one named hero.
│   ├── dark-elf/
│   │   └── hair/<family>/*.json    one skeletal example (midnight-cascade.json), not yet wired
│   │                               to any hero's hairStyleComponent
│   └── human/                      ✅ the Drakn sisters' race — hair moved here from the retired
│       └── cosmetics/              "universal" bucket, since every current style was designed
│           └── hair/<family>/*.json    for human presentation specifically (44)
│
├── wardrobe/                       ✅ CORE wardrobe: generic pieces + the standard D&D fantasy set, laid
│   │                               out <kind>/<family>/<piece>.json. A card's components pull
│   │                               interchangeable slot-fillers from here (see "Scopes" below).
│   ├── armor/{plate,leather,mail,robes,bikini}/
│   ├── clothing/{gowns,dresses,sets,robes}/
│   ├── headwear/{helms,circlets,crowns,hoods,hats}/
│   ├── weapons/{swords,daggers,polearms,staves,bows,wands,blunt,axes,shields}/
│   ├── props/{tomes,...}/          held items that are NOT weapons (books, instruments, vessels)
│   ├── jewelry/{necklaces,sets,bracelets,earrings,anklets,belts,rings}/
│   ├── footwear/{boots,heels,sandals,barefoot}/
│   ├── capes/{cloaks,short-capes,mantles}/
│   ├── accessories/{bags,quivers,bracers,gloves}/
│   ├── swimwear/<type>/*.json      A-pose UNDERLAYERS by type (bikini, lingerie, athletic, one-piece, backless, trunks), swappable (triangle-bikini default,
│   │                               swim-brief default male, multicolor, high-waist, bandeau,
│   │                               sporty, one-piece, board-shorts, athletic-trunks)
│   └── effects/{ambient,eyes}/
│
├── cosmetics/                      ✅ CORE cosmetics not tied to a race: makeup/<family>/*.json
│                                   (soft-glam, smoky-eye, statement-lip). Core human hair stays
│                                   under races/human/cosmetics/hair/.
│
├── themes/                         ✅ THEME PACKS, one self-contained folder per culture or event:
│   │                               greek, roman, egyptian, norse, celtic, danish, pirate, ninja, samurai,
│   │                               aztec, steppe, peasant, alchemist, eclipse (culture) and thanksgiving,
│   │                               halloween, christmas, spring, autumn (event). Each has a theme.json manifest and
│   │                               the same layout as the core: wardrobe/<kind>/<family>/,
│   │                               cosmetics/{hair,makeup}/<family>/, backgrounds/<realm>/<family>/,
│   │                               and, for the newer packs, motion/ and motion/expressions/.
│   └── <theme>/theme.json          (schema: _schema/theme.schema.json)
│
├── dragons/                        ✅ CATEGORY: all 10 Elder Dragons seeded (elder-dragons/*.json),
│   └── elder-dragons/              aligned by element to the female Drakn sisters per the codex's
│                                   Element Alignment table. Only Pyraxis is grounded in archived
│                                   content; the other 9 are first-pass invented, colour-grounded
│                                   in their paired hero's own palette. Each now has its own
│                                   text-to-image A-pose/Head via _sets/elder-dragons/ (see
│                                   _templates/dragons/) — but no outfit/scene stage yet, since a
│                                   dragon doesn't wear armor/clothing the way a humanoid hero does;
│                                   Pyraxis is additionally referenced as a companion/ placement
│                                   piece inside Draknora's own scene (two different concerns).
├── pets/                           ⬜ CATEGORY: future.
├── buildings/                      ⬜ CATEGORY: future.
├── realms/                         ✅ CATEGORY: the WORLD a scene lives in — fantasy.json (canon, the
│                                   default for every scene) and modern.json (fun tests, not canon).
│                                   A realm supplies the setting sentence ({{REALM}}) and the bans
│                                   that keep the other world out ({{REALM_NEG}}: modern objects,
│                                   cars, neon ... for fantasy).
├── studio/                         ✅ CATEGORY: what makes a STUDIO render (grey backdrop, flat light)
│   ├── views/body/*.json           different from a scene: camera/subject orientation for the
│   ├── views/head/*.json           reference library — front, 3/4, profile, back, looking down, chin
│   └── framing/*.json              up, over the shoulder ... (left/right are camera-relative), and
│                                   how tight a head shot is (bust-up, face close-up, chest and hair).
└── backgrounds/                    ✅ CATEGORY: split by REALM, and the folder IS the realm:
    ├── fantasy/                    canon scene backgrounds (D&D-style: castle/, cityscape/ (a medieval
    │                               citadel, never a modern city), dungeons/, elemental/, evening/,
    │                               forests/, frozen/, coast/, mountains/, highlands/, canyon/, swamp/,
    │                               temple/, tavern/, camp/ — one or more per element).
    ├── studio/                     grey-even (default for every studio stage, since Oct 26),
    │                               grey-beauty-light, cream-even, cream-beauty-light, white-high-key, grey-seamless — the lighting
    │                               lives in the piece, not buried in templates.
    └── modern/                     real-world locations (city street, cornfield, kitchen, rooftop) for
                                    realism experiments only, never game art.
```

**"Universal" was retired.** It broke down once dragons/buildings were on the horizon — armor/
weapons/clothing aren't universal to the whole game, only to humanoid characters, and even within
that scope the content that actually exists was written for human presentation specifically.
`motion` became its own top-level category instead (poses are action, not appearance — genuinely
non-racial), and `hair` moved under `races/human/cosmetics/`.

**Different complete outfits can need different slot sets** — Bone Armor uses
Wearing/Arms/Jewelry/Back/Legs&feet/Holding; the archived Raven outfit instead has Drapes and
Belt&kit (no Holding at all). That's expected, not a bug: a new outfit shape may need its own
template variant rather than forcing every outfit through one fixed slot list. The **scene** stage
has three template variants for this reason (see "Complete vs staged scenes" below): `scene-staged-human.txt` (preserve everything from a prior
stage, only add atmosphere — the **two-stage** path: feed in an already-rendered clothing/armor
image), `scene-complete-human.txt` (describe the outfit directly — the **single-stage**,
A-pose-in/full-scene-out path; its optional `Companion:` line takes `components.companion` for a bonded
pet/dragon; martial heroes set `components.eye_effect: "off"` to drop the casting-eyes line) and `scene-minimal-human.txt` (wearing/pose/effects/background only — no
jewelry/weapon/companion slots, for lower-priority content like the Angel Primes test-bed where
footwear is baked into the one bundled `wearing` piece instead of decomposed). A **companion** is
its own piece, deliberately separate from `background` — the dragon's identity/placement is one
reusable concern, the environment it flies through is another.

**A sister's dragon companion comes from her Elder Dragon's identity.** Each dragon in `dragons/elder-dragons/` has two frames in its `companion/`
folder: `<slug>-companion.json` (the identity's description with `[[PLACEMENT]]`/`[[DETAIL]]` gaps) and `<slug>-companion-distant.json` (just the opening and name,
for scenes that word the dragon themselves). The sister's piece (`heroes/drakn-sisters/<sister>/companion/*.json`) `extends` a frame and sets `vars` for where the dragon is,
and her scene cards name that piece. Change a dragon's look in its identity, then run `python tools/art/dragon_companions.py --apply` and regenerate; the validator
rejects a sister companion piece that does not extend a dragon frame, and a scene card that types the dragon instead of naming a piece.

### Scenes: series, character, theme

Scenes come in three tiers, and a card's tier decides who shares it:

| Tier | Cards | Shared across | Purpose |
| --- | --- | --- | --- |
| **Series** | Lineup, The Dawn, The Bond, Robe, Casting (elegant-casting), Battle, Enchanted Evening, Signature | every angel and every sister, same pose, framing and template | the consolidated marketing pictures: the same scene for all of them, side by side or composited (the Lineup is the flat-backdrop cut-out made for compositing, the others differ only in her own outfit, effect and element realm) |
| **Character** | per hero: *duty* and *quiet* (angels, by alignment rank), *domain* (angels and sisters, by element), *craft* and the *realm series* (sisters, by class and element) | no one: it is what she is doing because of who she is | unique cards for each hero, not only signature cards |
| **Theme** | one folder per theme pack, plus a *celebration* scene per hero from her element's pack (coronation, masquerade ball, midwinter festival, siege defense, victory feast) | heroes of the same element share a pack, never a scene | holidays, ceremonies, battles and celebrations |

The character tier is **data, not code**: `data/art/_settings/scene-recipes.json` holds a recipe per scene (the pose, the effect, what she wears and holds, which backgrounds, an optional realm). The angels' duty, quiet and domain scenes and the sisters' domain and craft scenes are table recipes: one base recipe per set and sex (`_base_sets/<set>/<sex>/5_Scenes/character/`) becomes each hero's scene at generation from her row, with her own picks (background, armor boots, a robe) in `_scene_picks.json` beside those scenes; a hero no row covers fails `validate_data` and blocks prompt generation (see the [authoring reference](../../docs/design/art-base-sets-authoring.md#recipe-and-defaults-keys)). The other character cards (celebration and the realm series) are committed in each hero's folder.
*Duty* and *quiet* follow the angel's alignment rank: pristine angels keep **Vigil** and sit in a **Cloister**, the fallen walk out of the **Reckoning** and sit in a **Ruin**, with Blessing and Garden, Judgment and Study, Reckoning and Watch Fire between. The darker bands also use the gothic realm and the gentle ones the pastoral realm.
*Domain* is the element at work in its realm (eleven recipes), *craft* is what a Shaman, Shadow Knight, Bard, Necromancer, Summoner, Wizard, Enchanter, Cleric, Druid, Magician or Alchemist does, and *celebration* maps an element to a theme pack. To add a scene type, add a recipe; the validator checks every rank, element and class is covered.
**The realm series** (`5_Scenes/realm/`, the sisters) puts a hero in her own country as a place, scene by scene: *Homeland* (establishing), *Wayfarer* (on the road), *Settlement*, *Weather* and *Nightfall*, plus her class's *Haunt*.
Each scene asks for a background by **role** from `backgrounds/fantasy/country/<element>/` and sets the realistic `realms/<element>-lands`, so the same places serve the sisters, the males and later common and uncommon cards.
`{mat}` in a recipe is the element's material phrase from `data/art/_settings/materials.json` (plural, so use plural verbs) and `{{MAGIC}}` her magic colour; the cards write in `5_Scenes/character/`.

### Complete vs staged scenes

Every scene card is one of two kinds, readable from its **name** (no folders, no opening the file):

| Kind | Incoming image | How to tell | Used for |
| --- | --- | --- | --- |
| **Complete** (default) | the hero's A-pose in the bikini | no marker; template is `scene-complete`, `-with-companion`, `-combat` or `-minimal` | every `*-scene-signature` and every themed scene |
| **Staged** | a pre-rendered stage image (an armor or clothing render) | `-staged-` in the artId and file name, `_Staged_` in the output name, template `scene-staged-human.txt` | experiments that reuse an existing render |

A complete scene fully describes the result in JSON (outfit, pose, effects, companion, background, realm), so it can be
run from any A-pose with no earlier art. Its pose can be a motion piece, a literal, or `+literal` to adjust a default.
The validator enforces the naming so the two kinds can never be mixed up. Every sister has a
`*-scene-staged-enchanted-evening` card: the incoming image already carries hair, makeup and outfit (a finished
render, or just the metallic bikini A-pose), and the pass adds only the scene, ambient glow, a pose/wind adjustment and
her dragon companion (the companion line is optional in the template). To use a pre-styled image with a complete scene
instead, set `"hairFrom": "incoming"` on the card so hair comes from the image, not the hero description.

**Scene naming, uniform for every scene card** (validator-enforced): file name = artId = `<hero-folder>-scene-<name>.json`
(the full hero folder, e.g. `corin-tidewalker-scene-signature`), and the output is
`prompts/<group>/<Hero>/5_Scenes/<family>/<Hero>_Scene_<Name>.txt`. Staged scenes insert `staged` after `scene`
(`drakness-scene-staged-enchanted-evening` -> `Drakness_Scene_Staged_EnchantedEvening.txt`).

**Motion component tokens join into ONE token per slot, not one-per-field** — a rich motion
component (editorial/breeze/body/head/pose) referenced for a scene's `pose` slot becomes a single
combined `{{POSE}}` line, not several new template tokens. This keeps the template token surface
flat regardless of how rich the underlying piece is — the fix for "pose" previously being a
hand-typed literal string on several scene cards instead of a real, reusable `motion/standing/...`
component (now corrected).

**Motion is "faceless" — gaze and expression are their own concern, with a default** — a motion
component only owns the *physical* side of a pose (body/head/limb detail); it carries a
`defaultGaze` and `defaultExpression` purely for convenience, so referencing a motion normally
"just works" without having to also pick a gaze/expression every time. Both are folded into the
joined `{{POSE}}` text automatically. A scene can override either independently — declare its own
`components.gaze` and/or `components.expression` (pointing at a `motion/expressions/*.json` piece,
or a brand-new one, or just a literal inline string) — and that value is substituted **in place**
of the motion's own default, with no risk of both appearing and contradicting each other (e.g.
"alluring... fierce"). See "Field-name vocabulary" below for exactly how this is enforced.

**A motion's own default may itself point at a shared `motion/gaze/` or `motion/expressions/`
piece, instead of inlining literal text** — when an audit found the same `defaultGaze`/
`defaultExpression` string duplicated verbatim across several unrelated motions (e.g. "eyes to
camera." on both `over-the-shoulder-glance` and `three-quarter-glamour`), the duplicated value was
extracted into one shared piece and every motion that used it now references that piece by path
instead of repeating the text — single source of truth, no drift if it's ever tweaked later. A
motion whose gaze/expression is genuinely one-off keeps it as inline literal text; only genuinely
*repeated* text gets extracted. This is the same path-or-literal duality `components.<slot>`
already has, just on the read side (`_resolve_field_value()` in `gen_prompt.py`) instead of the
override side (`_is_literal_ref()`).

**Known gap: most of the motion/wardrobe library has female pronouns baked in** ("her"/"she"),
since it was authored for the Drakn sisters first. Fixed so far: `wardrobe/effects/soft-ambient-glow.json`,
`backgrounds/fantasy/dungeons/ossuary-violet-sky.json`, `backgrounds/fantasy/cityscape/citadel-skyline-dusk.json`,
`backgrounds/fantasy/elemental/rising-flames.json` — each caught only when a male hero's card actually
reused the piece and surfaced the mismatch in generated output. The rest of `motion/` (poses
themselves, not just backgrounds) has not been swept — pick pronoun-neutral pieces, or write a
fresh literal, when building a male hero's scene until a proper cleanup pass happens.

**Archetype-grouped defaults for the male roster** — rather than inventing 10 unique armor/weapon
sets, the 10 `drakn-bound` heroes share 3 default wardrobe groups by class archetype: **Tank**
(`wardrobe/armor/plate/plate-tank.json` + `wardrobe/weapons/swords/broadsword-and-shield.json` — Draknare,
Lyran, Hauk), **Striker** (`leather/leather-striker.json` + `swords/greatsword.json` — Ignis, Torvald,
Dorian, Zephyr), **Rogue** (`leather/leather-rogue.json` + `daggers/paired-daggers.json` — Nizaras,
Malakor; Corin uses the same armor with `polearms/trident.json` instead, fitting his Beast Lord/
Water theme). All embed `{{PRIMARY}}`/`{{ACCENT_SOFT}}` so each hero renders in his own palette.
A `scene-combat-human.txt` template variant was added alongside the 4 caster-oriented scene
templates — it dropped the hardcoded "Eyes glowing {{ACCENT_SOFT}}, luminous, mid-cast" line (and
the bust-related negative-prompt terms), which doesn't fit a non-caster martial hero standing in
a signature scene. Since December 31 these cards use `scene-complete-human.txt` with
`components.eye_effect: "off"` instead (same prompts). This first pass is deliberately bare-bones (one armor set, one signature scene
each) — the Iridescent/Raven-style per-hero decomposition the Drakn sisters have can follow later,
per-hero, as each one gets real design attention.

**Signature scenes: gaze toward camera, and an "effects" layer for every one** — two rules
enforced across every signature scene after an audit found violations: (1) the pose's `body`/`gaze`
should keep the face substantially toward camera — a true side-profile motion hides too much of
the face for a card meant to represent that hero (this is why Draknora's Dragon Flight switched
from `motion/standing/side-profile-elegant.json` to `three-quarter-glamour.json` — a 3/4 turn
still reads as dynamic but keeps most of the face visible; pure off-camera/profile motions are
fine for glamour-library variety, just not for a hero's signature card). (2) every signature scene
should have *something* in its `effects` slot beyond a flat "no additional magical effects" —
swirling leaves, drifting ice crystals, dust, mist, static, whatever fits the hero's element —
literal text is fine, it doesn't need to be a shared reusable piece unless the same effect is
likely to recur elsewhere. A hero-specific detail tied to a *specific worn item* (e.g. Draknora's
"flames around her glowing sandals") belongs in the scene's `effects` slot, not on the footwear
piece itself — the footwear (`wardrobe/footwear/heels/glowing-strap-heels.json`) is shared across many
heroes in their own palette, so baking in a permanent flame effect there would leak onto every
other hero wearing it; the effect is a property of *this scene*, not of the shoes.

`prompts/` mirrors the **`_sets/`** contents exactly — one level flatter than `data/art/`, since
everything under `prompts/` is already generated art output (no sibling non-art content to
disambiguate from, so no `_sets/` wrapper needed there):

```text
prompts/
├── _archive/                        Historical reference only (old hand-crafted system).
├── drakn-sisters/
│   └── <Hero>/<phase>/<family>/*.txt
└── angel-primes/
    └── <Hero>/<phase>/<family>/*.txt
```

`data/art/_sets/<group>/<slug>/<phase>/<family>/...` → `prompts/<group>/<Hero>/<phase>/<family>/*.txt` (the same folders).
Definitions never get mirrored into `prompts/` — they aren't "generated," they're read.

---

## Glossary

| Term | Meaning | Example |
| --- | --- | --- |
| **category** | What *kind* of subject | `heroes`, `races`, `wardrobe`, `motion`, `dragons`, `pets`, `buildings`, `backgrounds` |
| **group** | A themed hero roster, same name used on both layers | `heroes/drakn-sisters/` (definitions) ↔ `_sets/drakn-sisters/` (assembly) |
| **specificity tier** | How widely a piece can be reused | `wardrobe` (any outfit/hero/race) → `races/<race>` (a race) → `heroes/<group>/<hero-slug>` (one hero's signature piece) |
| **component** | A single complete reusable trait, referenced by a card's `component` field | a hairstyle, a motion pose |
| **slot / piece** | One named part of a composed outfit, referenced by a card's `components` dict | `wearing`, `jewelry`, `holding` |
| **stage** | Which generation step | `pose`, `head`, `hair`, `motion`, `armor`, `clothing` |
| **family** | A sub-grouping of a component or card, for navigability | `down`, `walking`, `romantic` |

---

## How a card actually gets generated

A `_sets/` card JSON has pointers: `heroArt` (a definitions-layer hero file), a stage `template`,
and **either** `component` (one complete reusable trait — hair, motion) **or** `components` (a
dict of named slots, each pointing at its own small piece file — armor, clothing). A piece file's
single content field (by convention `description`) becomes the token named after its *slot*
(`components.jewelry` → `{{JEWELRY}}`), not the piece's own field name — that's what lets the same
piece fill the same slot in many different outfits. `tools/generators/gen_prompt.py` resolves
everything, fills `{{TOKENS}}`, and writes the result to the prompt the card's own path names under `prompts/`. The generator
itself has **zero hardcoded paths** — every path is a string field on the card JSON, so
moving/renaming folders only ever means updating path strings, never generator logic.

**`heroArt` doesn't have to be a humanoid hero** — if the loaded identity is a dragon (no `art`
key, e.g. `dragons/elder-dragons/pyraxis.json`), `generate()` branches to
`tokens_for_dragon()` instead of `tokens_for()`, producing a much smaller token set (`{{DRAGON}}`,
`{{DESCRIPTION}}`, `{{ELEMENT}}`; name and element come from the dragon's card via `cardId`) for the
dragon archetype's own text-to-image templates
(`_templates/dragons/pose-dragon.txt`, `head-dragon.txt` — no incoming reference image, no
"maintain fidelity to the reference image" line, since there's no existing dragon photo to edit
from; the whole image is generated from the identity file's own `description`).

Example — swapping a weapon without touching the armor at all:

```jsonc
// data/art/_sets/drakn-sisters/drakness/4_Wardrobe/armor/drakness-armor-bone-scythe.json
"components": {
  "wearing": "data/art/heroes/drakn-sisters/drakness/armor/bone-wearing.json",
  "arms": "data/art/heroes/drakn-sisters/drakness/armor/bone-arms.json",
  "jewelry": "data/art/wardrobe/jewelry/necklaces/bone-skull-pendant.json",
  "back": "data/art/wardrobe/capes/short-capes/simple-black-leather.json",
  "legs_feet": "data/art/heroes/drakn-sisters/drakness/armor/bone-legs-feet.json",
  "holding": "data/art/heroes/drakn-sisters/drakness/weapons/reaper-scythe.json"
}
```

`bone-dagger.json` is identical except the last line points at `weapons/ornate-dagger.json` —
verified byte-identical generated output except the one `Holding:` line.

**CLI filtering** — no-args generates everything under `_sets/`; composable flags narrow it down:

```bash
python tools/generators/gen_prompt.py                                     # everything
python tools/generators/gen_prompt.py --group drakn-sisters               # one group
python tools/generators/gen_prompt.py --group drakn-sisters --slug drakness
python tools/generators/gen_prompt.py --group drakn-sisters --slug drakness --stage hair
python tools/generators/gen_prompt.py --group drakn-sisters --slug drakness --stage hair --family down
```

**Cleanup previews deletion, not regeneration** — `--cleanup` first regenerates the selected
prompts, then *previews* `.txt` files that no longer match any current card's output (e.g. leftovers from a
renamed `artId`/`output`, exactly what happened when Drakness/Draknora/Drakneta's bespoke scenes
were renamed to the canonical `Signature` naming); nothing is deleted until you also pass `--yes`.
Scoped to the **exact directories** that received an output this run — not the whole group — so a
narrow `--slug`/`--stage` run can never flag a sibling hero's untouched files as orphans just
because they weren't part of that run (an earlier draft of this scoped by group only, which a
quick test caught doing exactly that — fixed before it shipped). Never touches `prompts/_archive/`.

```bash
python tools/generators/gen_prompt.py --cleanup                            # regenerate, then preview deletion
python tools/generators/gen_prompt.py --cleanup --yes                      # regenerate, then delete orphans
```

A generation error exits nonzero and skips cleanup; earlier successful prompt
writes are not rolled back.

---

## Future direction: organizing templates by rarity/card-type (documented, not built yet)

Noticed while building signature scenes: a Transcendent/Mythic **signature** card (companion,
elemental effects, hero-specific weapon) is a fundamentally richer *kind* of card than a Common/
Uncommon **unit** card will be — they probably shouldn't share a template file long-term, the way
the old `scene-combat-human.txt` diverged from the caster-oriented scene templates for a different
*reason* (non-caster vs caster). As the roster grows past heroes into units/buildings/tactics,
template naming/organization will likely need a second axis beyond "archetype" (`heroes/`,
`dragons/`) — something like **card tier/type**, so it's clear at a glance which templates are
rich "signature/hero" cards (full effects, companions, backgrounds) vs. simpler mass-produced
card types, vs. the existing `pose-*`/`head-*`/`armor-*` **studio-background test** stages (grey
backdrop, no scene) that exist purely to validate a look before it reaches a real card. Concretely,
once that content exists, expect to need: **building** card templates (architecture, not a figure),
**unit/troop** templates (likely simpler than hero signature scenes — fewer unique effects), and
eventual **foil/"shiny"/alternate-art** variants (extra shimmer/glow effects layered on an existing
signature scene — possibly the *same* template with an added effects field, possibly its own
variant; genuinely undecided until that content exists to design against). Also worth doing once
there's enough signature-scene content to look for patterns: "mining" the signature `.json` files
for genuinely-repeated phrasing/effects and pushing those back into shared `wardrobe/`/`backgrounds/`
pieces, the same way `motion/gaze/`, `motion/expressions/`, and the archetype-grouped male wardrobe
defaults were extracted this session — only once duplication is *verified*, not speculatively.
**Deliberately deferred** — there isn't yet enough built in each of these areas to design the right
split with confidence; forcing a taxonomy now risks guessing wrong and reshuffling later for nothing.

---

## Tag slots: templates are thin shells, pieces carry the text

The direction of travel: a template holds only what is truly specific to a stage; everything reusable is a
`{{SLOT}}` filled by a proven piece. A card overrides any slot with `components.<slot>` (a piece path, a literal, or
`+literal` to extend). A slot a card leaves empty falls back to `SLOT_DEFAULTS` in `gen_prompt.py` (by stage, and by
sex where it differs), so existing cards need no change.

| Slot / token | What it is | Pieces | Default |
| --- | --- | --- | --- |
| `background` | Where the subject stands; studio `grey-even` also includes lighting, while `light-grey-seamless` is backdrop-only | `backgrounds/studio/*`, `fantasy/*`, `modern/*` | studio `grey-even` (light neutral grey) for every studio stage; **required** on scenes |
| `realm` | World rule + bans (`{{REALM}}`, `{{REALM_NEG}}`) | `realms/*.json` | `fantasy` on scenes |
| `view` | Camera/subject orientation | `studio/views/body/*`, `studio/views/head/*` | front |
| `framing` | How tight a head shot is | `studio/framing/*` | `bust-up` |
| `expression` | Facial read | `motion/expressions/*` | per stage and sex (above) |
| `underlayer` | What the A-pose wears | `wardrobe/swimwear/*`, hero `wearing/` pieces | triangle bikini / swim brief |
| `footwear` | The A-pose shoes: the `Footwear:` line of the Alpha pose, Bare Neutral and Layers templates (`{{FOOTWEAR}}`) | `wardrobe/footwear/*` | each sister's signature heels; `data/art/_settings/studio.json` `aPoseFootwear` is `barefoot` (default) and switches every female A-pose and underlayer test at once; `signature` brings back her heels, and a card's own `components.footwear` always wins |
| `eye_effect` | Scene eye glow | `wardrobe/effects/eyes/*` | `partial-glow` |

Pieces may carry an optional `tags` list (e.g. `studio`, `profile`, `swimwear`) purely for finding and ideation;
tags are never rendered. A piece's `negatives` list becomes a `{{<SLOT>_NEG}}` token (the realm uses this).

**Studio vs scene.** Every stage has one of two classes, defined in `data/art/_schema/stages.json` (the validator
checks it): **studio** (`poses`, `head`, `hair`, `motion`, `armor`, `clothing`, `showcase`) is a studio-backdrop render (light grey, or for `showcase` a coloured backdrop with magic and flair) for clearly
seeing the subject, an outfit or an armor piece, and may still include motion (a catwalk, a battle stance); **scene**
(`scene`, staged scenes included) adds a realm, background and effects. Anything that is not a scene is studio. The
class also drives workflow routing: sister studio and scene work both go to the `Drakn Sisters` workspace (and Drakness to her own as well; see `workflows/README.md`). Canon scenes are always the `fantasy` realm; the validator rejects a scene
whose background folder doesn't match its realm, so a modern location can only appear if a card explicitly sets
`components.realm` to `realms/modern.json` (the Angel Primes' `scene/modern/` cards, for fun).

**Template folders were deliberately not split** (e.g. `studio/` vs `scenes/`): that would mean rewriting ~300 card
paths for no behaviour change. Split when buildings/units/armor-only renders add a second axis of templates.

## The studio reference library (built from the A-pose)

### Alpha studio pose options

The humanoid Alpha assemblies can select reusable `view`, `background`,
`lighting`, `photo_style`, `camera`, `likeness` and `hair_policy` components
where their templates expose those slots. Legacy pose and first-shot base
shells use compatible defaults when a selection is absent; Alpha defaults
include a light-grey background, neutral light, full-length framing and
face likeness. The shared pose shells also serve later phases, which retain
their legacy view and photography defaults.

Existing A-pose cards remain in place. Their relaxed three-quarter (`-3qr`),
grounded three-quarter (`-3qg`), crouch (`-crouch`) and, where the source is
not already an A-pose, A-pose (`-a`) counterparts are base-set recipes that
name their source in `poseSource`; a new pose variant is added to the base
set, not per hero. They cover Angel Primes, Drakn Sisters (including
Drakness), Sovereign Females and Sovereign Males. Bound and dragon phase-root
poses are outside this humanoid Alpha batch. A gesture-bearing Female silk
outfit has no standard pose variants.

For new variants, retain the identity and phase prefix and add a final pose
suffix without `pose`: `-a`, `-3qr` (relaxed three-quarter), `-3qg` (grounded
three-quarter) or `-crouch`. Prompt and workflow stems use `_A`, `_3QR`,
`_3QG` and `_Crouch`. The grounded studio selection allows the footwear's
natural heel position rather than requiring both soles flat. `notes` explains
the recipe and `poseSource` records its source assembly's filename stem; both are metadata,
not prompt text. The scaffolder reports a missing source as an error. An
existing equivalent recipe is retained rather than
overwritten. Moving the source without changing its filename leaves the link intact.

Each 1_Alpha folder holds one pose group: a source plus its `-a`, `-3qr`,
`-3qg` and `-crouch` variants. A phase's primary group may sit at the phase
root (for example `1_Prime` or `2_Bare`); every additional group gets its own
subfolder named for the outfit or variant, such as
`4_Outfits/dresses/halter`, `4_Outfits/source/apose` or
`1_Prime/custom`, below the family folder the layout requires. The folder
sets only the workspace install folder and render output prefix; prompt and
workflow names are unchanged. `validate_data.py` reports a folder mixing
several groups. Scaffolded variants land beside their source.

The generic Female outfit studies include reusable silk robe, yoga and
western pieces in `robes`, `sets` and `costumes`. Each has an A-pose baseline
and relaxed three-quarter, grounded three-quarter and crouch variants.
They select the reusable outfit-replacement edit policy, studio components
and source-face likeness; they are test recipes, not visually accepted looks.

The separate Female Prime `_AR` pilot selects
[`standing-a-pose-relaxed.json`](studio/views/body/standing-a-pose-relaxed.json):
an A-pose with a slight weight shift and forward foot. It does not replace
the standard A-pose or imply visual acceptance. To add another pose, select
a compatible reusable `view` on a new assembly with a unique ID and output;
the scaffolder currently covers the four selections above, not every
available view. It reuses `crouched-forward-camera.json` and a pose-flexible
barefoot piece rather than requiring flat feet in a raised-heel crouch.

Pose variants select a reusable `view` and request that pose from the
incoming image. Alpha Bare, footwear and celestial edit templates preserve the
incoming pose when no view is selected; when a view is selected, they request
it instead and do not prohibit changing pose. These variants also select
reusable studio background, lighting, camera and photography pieces. Their
input may be a source photo or an earlier image: the configured input role
supplies a default, not proof of the pose or a guarantee of the result.
Choose the intended source in the workflow's Load Image node. The image
model's ability to change pose while retaining identity remains a visual
test, and denoise may need adjustment.
For hairstyle, an explicit `hair_policy` wins; otherwise the Alpha pose and
ordered-reference shells use the identity hairstyle when specified and
preserve the incoming hairstyle when it is not. The reference
`hair-down-swept-reference.json` preserves the incoming length and brings
longer hair forward; `{{HAIRSTYLE}}` selects an identity style instead.
Review color, style and preservation choices together before changing them.
Generated results and real-image likeness require visual testing.

The reusable `reference/appearance/preserve-face-shape` piece is selectable
in Edit, Alpha and pose-stage shells exposing `likeness`. The shared pose
shell emits its positive instruction but does not currently emit that
piece's negatives. Selecting it in later poses is opt-in; existing pose
cards are not changed. FireRed Prime uses the same prompt as Qwen; see
[Prime inputs](../../docs/art/prime-flows.md).

Every hero's A-pose (Alpha 1 Prime, then the Bare and Barefoot images) is the baseline; a library of studio references is derived from it so a specific close-up or
angle can later be fed in as an image reference instead of re-describing the face with JSON. The studio cards are
committed per hero or supplied by a base set; generate a hero's prompts with:

```bash
python tools/generators/gen_prompt.py --group angel-primes --slug angelica
```

Per hero: 6 body views (3/4 L/R, profile L/R, back, back-glance), 8 head views (3/4 L/R, profile L/R, looking down,
chin up, over shoulder, tilt), 2 extra head framings (face close-up, chest and hair) and 4 head expressions.
The Angel Primes are the test bed for all of this (colourful underlayers make direction changes visible); sisters
and bound heroes only need their signature armor, motion, hair and poses, plus the library where it is useful.

## Element palette and signature metal

Each sister's `palette.primaryColor` is her element's frame colour (it will also drive card borders and effects), so the
ten primaries are chosen to overlap as little as possible and to read as their element. Bound heroes follow their
element's hue (Dorian is a darker "Storm Gold" so he is not a twin of Drakneta).

| Element | Primary | Signature metal |
| --- | --- | --- |
| Darkness | Midnight Violet | polished silver |
| Fire | Flame Red | burnished copper |
| Grass | Emerald Green | antique gold |
| Ice | Glacial Cyan | brushed chrome |
| Water | Deep Oceanic Blue | polished platinum |
| Light | Radiant Rose Gold | radiant rose gold |
| Earth | Deep Burnt Sienna | antique bronze |
| Lightning | Electric Gold | bright gold |
| Wind | Windswept Jade | polished nickel |
| Poison | Toxic Orchid Magenta | tarnished brass |

- The primary is rendered with a **metallic finish**: `palette.metal` fills `{{METAL}}`, and `art.defaultUnderlayer`
  (every sister uses `wardrobe/swimwear/metallic-triangle-bikini.json`) gives the A-pose a signature colour that carries
  into outfits.
- To dial it down for one card, set `components.underlayer` to a plain piece such as
  `wardrobe/swimwear/triangle-bikini.json`; outfits and scenes can also override colour directly in their own pieces.
- Eyes avoid repeating the primary where it would blur the identity (Draknava silver-grey, Drakneta espresso-brown).

## Prompt wording and negation review

Prefer clear, direct wording for the intended result, and use the `negatives` field for exclusions when that fits the task and engine. Image cleanup and preservation work can also require explicit negative instructions in the positive prompt, especially for engines without a negative-prompt input; decide from the intended edit and observed output rather than a blanket wording rule.

`python tools/art/negation_audit.py` (`bin\audit.cmd negation`, included in validation) reports heuristic command-like, potential flip-risk and other phrase matches in generated positive prompts. These are advisory review candidates only: they do not pass or fail prompts, generation or deployment. The report can trace wording to source files, but context and intended effects determine whether it should change. `data/art/_settings/negation-audit.json` contains the report patterns and paths excluded from its counts.
`python tools/art/identity_audit.py` (`bin\audit.cmd identity`, run by `validate.cmd`) checks that every angel, sister and bound hero defines hair, eye and skin colour (with negatives) and that the Prime prompt carries them, so no prompt needs a hand edit; for angels it also checks that the Bare prompt applies the individual build and that no female build uses a body-builder word (toned abs, arms and legs are fine).
`python tools/art/codex_drift.py` (`bin\audit.cmd codex`, run by `validate.cmd`) compares the roster pages in `docs/codex/heroes` (the SD roster tables, the sister, bound, dragon and angel pages) with the cards and identity JSON. Roster and card facts fail `--check`; copied art-identity text (palette, physique, dragon descriptions, angel builds) is reported as informational only, because that JSON is hand-tuned for rendering and the pages are not generated from it.

## Eyes, makeup, expression and hair: what each stage says

### Reference-preserving edit controls

The generic Female `0_Edit` assemblies use selected incoming-image policies;
Enhance can instead select identity hair, eye and skin values. The ordered
`edit-cleanup-human.txt` shell accepts selected `likeness`, `hair_policy`,
`body`, optional `wearing` and `legs_feet`, plus `view`, `camera`, `background`,
`lighting`, `photo_style`, `result` and `edit_task` components. An optional
`face_policy` can repeat an identity anchor at the end. The older
`edit-reference-human.txt` had no cards and is archived under
`_templates/_archive/` (December 30).
Each component supplies positive text and its own negative tokens. Component
tags support classification/search; tags themselves are never prompt text.
The template header's `Denoise ~lo-hi.` line is the stage default. An assembly's
optional `denoise` (for example `"~1.0"` on every Prime card) replaces it in
that card's prompt; omit it to use the template's value. The range must be
ordered within 0–1; a malformed range, a `denoise` on a template with no
Denoise line, or the retired `denoise_hint` field fails generation. The
workflow generator reads the rendered header; see
[Denoise defaults](../../workflows/README.md#denoise-defaults).
The `wearing` slot selects the same preservation, adaptation or target-outfit
pieces used elsewhere; Cleanup can deliberately repeat a selected outfit in
its separate result slot. For a template requiring `WEARING`, a card without
`wearing` can still supply either legacy `clothing_policy` or `clothing`,
including its negatives; supplying both legacy slots is an error. Existing
Alpha underlayer and experimental base slots retain their current routing and
default semantics pending a reviewed compatibility transition.

The two approved three-quarter views live in `studio/views/body/`:
`relaxed-three-quarter` (hand on hip) and `grounded-three-quarter` (both feet
flat, forward foot and bent knee). They support edit, alpha and pose assemblies
without changing the existing A-pose turnaround pieces. A lifted heel is an
accepted variation, not a visual rejection gate.
The generic Female Prime and the newer outfit auditions share the ordered
`alpha-reference-human.txt` template. Prime selects its A-pose, studio
outfit, barefoot and appearance components explicitly; Edit and outfit
assemblies can select different pieces or omit optional appearance sections.
Its old generated output remains unchanged until regeneration.
Source-outfit A-pose and three-quarter auditions and source-color gown,
halter and silk adaptations belong to `1_Alpha/4_Outfits` and use
`alpha-reference-human.txt` with reusable pose, appearance and photography pieces.
Gown and halter also have source-fabric-and-color alternatives; a separate
two-piece alternative retains source fabric rather than forcing silk.
These are selections for outfit transformations, not default instructions
for edits that leave the outfit alone.
The two older three-quarter outfit assemblies also live in `4_Outfits`,
using the ordered Alpha template and new output filenames. Their
face, physique, hair, outfit and framing policies remain independently
selected; backdrop and lighting are now separate selections. Their
older reference-bound prompts remain byte-identical under
`prompts/sovereign-females/Female`; the reference bindings use those paths
and prompt cleanup protects them even when no assembly selects them.
Background, Cleanup, Enhance and Full offer a shared trial ladder for Generic
Female, Angel Primes and Drakn Sisters. Named appearances come from their
existing identity JSON; Generic Female's palette remains source-relative.

| Variant | Intended selection |
| --- | --- |
| Plain | Preserve source appearance; each family performs its own edit. |
| Bust | Select the identity's bust or male chest without the broader figure. |
| Basic | Select identity hair, eyes, skin and bust/chest without the broader figure. |
| Enhance | Select the full identity figure and palette. |
| Plus | Add the full identity figure and adapt visible source fabric into the selected two-piece or male equivalent, with a fallback when no fabric is visible. |
| Custom | Independently selected background, edit task, result and wearing controls. |

Standard Pose selections use the chosen pose, source scenery, character
enhancements and a source-fabric outfit adaptation. Deluxe uses the existing
bedroom views, full character appearance, source-informed setting and lighting,
and task, result and wardrobe directions selected for each view. Legacy
`-pose` alternatives retain their selected pose, camera and expression while
using character identity details; male `-frame` alternatives remain distinct.
The hand-authored generic Custom examples retain their explicit overrides;
source-preserving or identity-based defaults follow each family's purpose.

Edit recipes and their custom policies are maintained as data, not
scaffolded or automatically realigned. Check the recipe's `custom_*` slot
before editing a policy in `policies/custom/`: several recipes can share
one policy. All six male base Edit Custom recipes preserve the input
outfit via `edit-custom-male-wearing.json`. Female's local showcases
select their own policies.
When an intended Custom change conflicts with defaults in multiple slots,
replace each affected policy explicitly: for example, a held item may require
both `edit_task` and `result`, and a new background may also require replacing
source-scenery instructions in those slots. Replacement does not silently
alter other controls.
These controls do not implement per-job GUI physique/hair overrides or imply
a visual-quality approval. See [shared execution recipes](../../workflows/README.md#shared-clothed-edit-recipes)
for the generation commands and runtime graph/settings boundary.

These selections were regenerated and deployed on Dec 3; visual acceptance
remains open. The agreed series rules follow.

#### Edit series decisions (Dec 1)

User decisions from the Dec 1 Edit series review, moved here from the archived
manual prompts plan. Selection is not proof of rendered results; visual
acceptance was tracked in the [art base sets plan](../../docs/plans/_archive/completed/2026-12-10-art-base-sets.md) (BS0, closed December 30).

- **Basic:** focus on the character's hair color, eyes, skin and bust without
  applying the broader body/figure aspects intended for `1_Prime`. Edit
  should not totally transform the person in the incoming image. Preserve
  facial likeness as requested for all Edit variants. Apply this definition
  across families while respecting appropriate character and input context;
  handling of identities with adaptive appearance remains a decision.
- **Background Basic follow-up:** the user reports that bust is not being
  applied as intended. The sampled generic, Angelica and Drakness cards select
  `figure-bust`, but that piece describes a general figure rather than the
  character's specific bust. Check the full identity-to-prompt path and
  conflicts, then compare renders; do not treat selection as proof of the
  desired output. Existing Basic recipes also need their Prime-frame/body
  selection reviewed against the agreed scope.
- **Enhance:** add more of the character's figure and characteristics that
  would otherwise be introduced in `1_Alpha`. Background, Cleanup and
  Enhance variants should preserve the incoming pose; if framing is expanded,
  continue that same pose rather than substituting a generic or new pose.
  Their respective backdrop and cleanup operations still follow each series'
  stated purpose. For `-enhance` and `-plus`, use the character's full
  figure details for both female and male characters, rather than only a
  generic bust and character frame.
- **Character-specific figure:** the generic female set may use a generic
  figure; named characters should use their own body art files. Trace how
  those data resolve into the prompts rather than assuming a selected generic
  component supplies character-specific features. Respect Basic's narrower
  attribute scope even when sourcing those features from character data.
- **Generic versus named consistency:** generic Female intentionally derives
  hair, eyes and skin from the incoming image, while named identities provide
  their own values. Keep that distinction, but align the variant purposes:
  the sampled generic Background Basic currently adds a generic body and bust,
  and all 32 sampled named Background Basic cards select an identity frame.
  Basic should instead select the appropriate identity bust or chest without
  the broader frame. The hand-curated identities remain unchanged.
- **Male Bust equivalent:** provide a chest-only counterpart sourced from
  the male character's own art data. Existing `-frame` workflows are
  frame-focused alternatives, not chest-only equivalents; preserve them
  unless their disposition is separately approved. The user also wants male
  figure enhancement at the same level as female figure enhancement, in
  parallel rather than with a reduced scope.
- **Full versus Full Enhance:** plain `edit-full` extends the incoming image
  into a head-to-toe view, including from a headshot, without applying
  character characteristics. Expand the background and infer a pose
  consistent with the visible source rather than imposing an unrelated
  pose. Full Enhance is a distinct variant that adds character enhancements.
  The user reports that the current Full result does not yet meet this
  intent; assess selected components and rendered behavior separately.
- **Unsuffixed versus suffixed:** standard unsuffixed Background, Cleanup and
  Full preserve the incoming person's characteristics. Suffixed variants
  apply selected character characteristics incrementally, according to
  their level, rather than unconditionally preserving source appearance.
  Custom remains user-directed. Character-specific selections should be
  sourced from that character's art data, not a generic stand-in.
- **Enhance clothing purpose:** Enhance also develops a more contoured outfit
  and can change or remove outerwear to show more of the figure, while keeping
  the incoming pose and extending the existing scenery. Standard Enhance
  preserves the incoming person's characteristics while adapting the outfit;
  its suffixed variants add their respective character characteristics. The
  outfit policies still need design and review.
- **Pose outfit:** the Pose series changes to its selected pose, retains the
  existing background, applies character enhancements and uses the same
  contoured-outfit/outerwear adaptation as Enhance.
- **Custom controls:** each Edit series needs a predefined `-custom` with
  suitable editable placeholder JSON pieces. A custom policy may append or
  replace as appropriate; make its selected mode and purpose clear. Use
  replacement when the intent is to override a default, not append a
  conflicting instruction. When no override is supplied, retain the default.
  Interesting examples such as holding a coffee cup or wine glass must not
  conflict with default clear-hands or prop-removal instructions. Test each
  control and replacement of its corresponding negative independently,
  without altering unrelated workflows.
- **Custom cross-slot conflicts:** the user selected explicit replacement of
  each relevant Custom control rather than automatic changes to other controls.
  For a held item, replace both task and result where both clear props; for a
  different setting, also replace any task or result that requires source
  scenery. Unchanged controls retain their selected defaults.
- **Plus outfit:** use Plus across the families to give a clearer view of
  the enhanced character while retaining the source context and pose, with
  each family handling its own background/environment. Use a standard
  two-piece string bikini for female characters and an appropriate equivalent
  for male characters, reusing the existing outfit's fabric rather than
  inventing new fabric. This differs from the contoured-outfit and outerwear
  changes used by the other Enhance variants. If only a shoulder or small
  amount of fabric is visible, use its color as a cue. If no fabric is
  visible, allow the model to choose rather than forcing an invented source.
- **Azaline appearance:** use her existing listed character palette in
  suffixed variants: black hair with a blue-steel sheen, pale steel-blue
  eyes and a fair neutral-cool complexion; unsuffixed variants continue to
  preserve source appearance. The later data-ownership clarification means
  her hand-curated identity and conflicting note must not be edited here.
- **Other adaptive Angel Primes:** apply the same rule to the 19 other
  Angel Prime art files with that adaptive note: use each character's listed
  colors in suffixed variants, while preserving source appearance in
  unsuffixed variants. Leave the hand-curated notes and identity data intact;
  surface the note conflict and any missing or ambiguous values.
- **Hand-curated data ownership:** character art identities and other
  pre-existing hand-curated JSON are user-maintained. Do not edit them or
  copy their descriptions into new JSON; build and maintain the assembly
  framework and allow the existing data to flow through it. The user rejected
  duplicating figure descriptions into Edit-specific data.
- **Character fields clarification:** use the existing character fields
  through the framework, even when a field combines details. The user owns
  curating those fields; new framework data must not copy their descriptions
  or add those details. Do not silently filter existing character data or
  substitute a generic description.
- **Authoring and execution split:** the user authors, tunes and expands
  hand-curated art data: identities, studies, wardrobe, policies and their
  wording. The assistant builds and runs the system as designed: generators,
  validation, tests and approved deployments. The user's hand-curated edits
  flow through every normal run unchanged. When the assistant finds a
  user-made expansion of existing pieces during a run, the expansion falls
  under this rule. The assistant does not reword, filter or re-author it or
  hold the run back for a new approval; it reports only actual failures or
  conflicts. Standing deployment, render and publication gates still apply.
- **Assistant execution limit:** separate from the rule above, the assistant
  does not itself render workflows that produce nude or
  sexualized edits of real-person reference photos. When it deploys a batch,
  it installs the workflows.  The data stays unchanged and still generates normally.
- **Non-explicit outfit adaptation:** the user approved updating the previous
  exclusion of clothing removal from real-person photo workflows for
  non-explicit outfit adaptations. The requested changes include fitting
  clothing, removing an outer jacket, and adapting existing fabric into the
  Plus outfit. New framework data should not add explicit anatomical
  descriptions; existing user-curated identity fields flow through as clarified
  above. This does not claim existing prompts or installed workflows have changed.
  This bullet recorded the scope of those earlier adaptations and governs
  framework data the assistant writes; later user expansions of curated pieces
  follow the authoring and execution split above.
- **Positive outfit wording:** describe the desired final garment and how it
  derives from the incoming outfit's visible fabric and color, rather than
  emphasizing removal. For example, specify the intended two-piece style and
  source fabric so the model need not choose an unrelated color. The existing
  same-fabric two-piece piece is the starting point; extend this approach to
  other selected clothing options, including the approved Deluxe directions.
  Apply the previously agreed fallback when no fabric is visible.

#### Deluxe starting direction (approved)

Keep the existing bedroom pose choices and custom controls; apply full
character enhancements and preserve facial identity, while deliberately
changing the pose. Use visible source fabric as an outfit cue and source
scenery, time-of-day and lighting as setting cues where available. Do not
pretend that an unseen detail is known. Each pose has a distinct wardrobe
direction, with an appropriate equivalent for different characters:

| Existing pose group | Proposed outfit/setting direction |
| --- | --- |
| Seated upright | Casual indoor clothing; source-informed bedroom. |
| Seated edge | Morning-style robe; bedroom light informed by the source. |
| Resting | Sleepwear; calm bedroom setting. |
| Side resting | A coordinated sleepwear set; softer bedroom setting. |
| Side propped | Relaxed indoor clothing; source-informed window/view. |
| Reclining | An evening robe or gown; source-informed room and light. |
| Resting propped | Comfortable lounge clothing; source-informed room. |
| Relaxed edge | A summer-weight or swimwear option when the scene fits. |

These are approved starting directions, not fixed time-of-day claims or a
decision to add new workflow variants. Check actual active pose inventory and
reusable pieces before implementation; allow the custom controls to override
defaults.

Every studio-backdrop stage uses the **same** studio eyes and makeup, so a full-body shot and the close-up agree.
Glow is only ever added in `scene` stages.

| Concern | Token | Used in | Notes |
| --- | --- | --- | --- |
| Studio eyes | `{{EYE}}` | pose, head, hair, motion, armor, clothing | Iris colour + striations + limbal ring, always "natural, not glowing"; `glowing eyes` is in those negatives. |
| Studio makeup/grooming | `{{FACE_STYLE}}` | pose, head, hair, motion, armor, clothing | Built in `gen_prompt.py` (`face_style`) from the hero's `eyeshadowColor` and `blushColor`, wording in `_settings/phrases.json` (`faceStyle`); "present, never heavy". Males get a grooming line. |
| Signature cosmetic colours | `{{LIP}}`, `{{EYESHADOW}}`, `{{BLUSH}}`, `{{NAIL}}` | pose, `FACE_STYLE`, scenes, makeup pieces | `palette.lipColor` / `eyeshadowColor` / `blushColor` / `nailColor`: **required for every female card hero** (schema-enforced), optional for males and test beds. Scenes print a makeup line only when a card picks a `components.makeup` piece. Core makeup pieces use the tokens; culture/event makeup keeps its own look. |
| Expression | `{{EXPRESSION}}`, `{{EXPRESSION_NEG}}` | pose, head, views | Defaults in `SLOT_DEFAULTS`: pose and head = `studio-soft-smile`, male pose = `studio-confident-soft-smile` (see below). The piece's `negatives` fill `{{EXPRESSION_NEG}}`. Override on a card with `components.expression` (a piece or literal). The pose also resets the source photo's head tilt and body angle. |
| Figure | `{{FIGURE}}` | pose, Bare | The physique fields in order, nothing added by the generator (see below). `raceAlignment` is a design note and is never rendered. |
| Figure frame | `{{FIGURE_FRAME}}` | selected character Edit components | The same identity-derived figure, excluding the bust field; a separately selected bust detail can supply that part. |
| Hairstyle | `{{HAIRSTYLE}}`, `{{HAIRSTYLE_NEG}}` | pose | From the hero's `hairStyleComponent`. `hair/down/center-part-natural.json` takes the hair down, centre-parted, keeping the source's natural texture; its `a_pose_negatives` (ponytail, bun, updo, ...) go into the negative prompt. |
| Hair, whole block | `{{HAIR_ESTABLISH}}` | pose (female and male) | The hair's style and `breeze` line, plus colour and highlights unless `hair` is a key detail (then they live in the Critical details block). |
| Critical details | `{{KEY_BLOCK}}` | pose (female default: hair, bust, eyes, skin, legs); any stage via `keyDetails` on the card | A short up-front block built from the identity (`keyDetails`: `hair`, `bust`, `eyes`, `skin`, `legs`). Whatever it carries is left out of the later Figure, Skin, Hair and Eyes lines, so nothing is said twice. Downstream cards list only what a given outfit tends to lose. |
| Fidelity to the incoming A-pose | `{{KEEP_LINE}}` | every stage that takes in an A-pose (head, views, motion, armor, clothing, scenes, showcase) | One line (`keepLine` in `_settings/phrases.json`) naming what to keep exactly: face, eyes, skin, makeup, figure, bust, hair colour, highlights and length. Those stages do not restate hair, figure, skin or eyes; poses that take in an original photo keep the full text. |
| Scene eye glow | `{{EYE_EFFECT}}` | scene templates | Chosen with `components.eye_effect`; default `partial-glow`. |
| (Soft iris-only eyes) | `{{EYE_SOFT}}` | inside the eye-effect pieces | Not used by the studio stages. |

Scene glow pieces live in `data/art/wardrobe/effects/eyes/`: `natural` (no glow), `iris-kindling` (glow just starting at the
iris rim), `partial-glow` (**default**, mid-cast, iris detail kept), `full-glow` (power peak, overrides the eye colour and
dominates the face). Override per scene card: `"eye_effect": "data/art/wardrobe/effects/eyes/full-glow.json"`.
`"eye_effect": "off"` drops the eye line (martial heroes). These alternatives exist for ideation: try them, then settle
which suits which art.

**Figure: standard plate, then the individual build.** The Figure line is the physique fields in order, then any `distinguishingMarks`:
female `build`, `torso`, `bust`, `arms`, `hips`, `legs`; male `build`, `chest`, `arms`, `waist`, `legs`. A card with `figureProfile: standard`
(Alpha 1 Prime, the only card fed the original photo) swaps everything but the bust for `standardFigure` in
`_settings/phrases.json`, so the first A-pose stays the clean lithe, slender bikini plate and does not fight the original. Every later card
(Alpha 2 Bare, Barefoot and Heels, underlayer tests, body views) uses the hero's own physique; Alpha 2 Bare says it in a `Body:` line and
re-asserts hair, eyes, skin and bust in a Critical details block, so the individual build and the likeness are set on a clean body, not on clothes
and a background. Males have no standard figure (no Alpha chain yet), so their X Pose uses the individual build. A physique field describes the body only: no skin colour (that is `palette.skinTone`), no
pose or stance (the A-pose sets that), no glow.

**Wording lives in data, not in the generator.** Every sentence `gen_prompt.py` adds to a hero prompt on its own (the keep line, the bust
key line, the figure negatives, the makeup and grooming lines, the default hair breeze, the standard figure, card-art grandeur, the dragon
field labels) is in `data/art/_settings/phrases.json`. Change it there and regenerate; a refactor of the generator must leave every
prompt byte-identical.

**The studio smile.** `studio-soft-smile` (copy of `studio-glamour` with the same chin, brows and gaze) draws a small, visible smile: lips
gently parted with at most a hint of the upper teeth, mouth corners lifted for soft creases and faint dimples, cheeks only slightly raised,
eyes wide open. A "closed-mouth smile" is read as neutral and "sultry" as a pout with heavy lids, which is why neither is used; its
`negatives` (wide smile, toothy, laughing, cheeks pushed high, squinting smile, closed neutral mouth, resting face) keep it small.
`studio-glamour-smile` (more teeth, lifted cheeks) and the older pieces stay available per card.

## Which colour drives what

The primary and accent colours drive broad things (armor, clothing, trim, edging). Fine-grained details have their own
`palette` properties, so no template or piece has to guess them from the accent:

| Property | Token | Drives |
| --- | --- | --- |
| `primaryColor`, `accentColors` | `{{PRIMARY}}`, `{{ACCENT_SOFT}}` | armor, clothing, footwear, shield and blade trim, swimwear |
| `metal` | `{{METAL}}` | metallic underlayer, jewelry metal |
| `magicColor` | `{{MAGIC}}` | eye glow, weapon and staff light, spell and scene effects |
| `gemColor` | `{{GEM}}` | gemstones in jewelry |
| `lashColor`, `browColor` | `{{LASH}}`, `{{BROW}}` | lashes and brows, natural and aligned to the hair |
| `lipColor`, `eyeshadowColor`, `blushColor`, `nailColor` | `{{LIP}}`, `{{EYESHADOW}}`, `{{BLUSH}}`, `{{NAIL}}` | makeup and nails |

The cosmetic, lash/brow, magic and gem properties are required for female card heroes (schema-enforced); males default to natural.
Lashes and brows are deliberately understated. To make them pop in one scene, set `overrides.palette` on that card
(for example `{"browColor": "bold dark brown"}`) or reference `{{LASH}}` / `{{BROW}}` in the scene's own text.

## Glamour and lair shots (daily posts)

Every card hero has a `<hero>-scene-glamour` card and every Elder Dragon a `<dragon>-scene-lair` card, built for
publishing one picture a day. Glamour shots (`scene-complete-human.txt` with
`components.photo_style` = `studio/photography/scene-glamour-85mm.json`) use an elegant outfit, an enticing pose for
the sisters or a powerful stance for the bound heroes, an element-matched background and understated magic (subtle
iris glow plus a light effect line). Lair shots (`scene-lair-dragon.txt`) are text-to-image: the dragon at rest in a
lair on the hoard its element would collect. Output names: `<Hero>_Scene_Glamour.txt`, `<Dragon>_Scene_Lair.txt`.

## Signature items match the character

A signature weapon should read as the hero's class at a glance (a Shaman's totem staff with hanging cloth and a shaman
symbol, a Druid's living-wood staff, a Cleric's sunburst staff), never a generic "skull staff". Each sister's staff lives in
`heroes/drakn-sisters/<slug>/weapons/`; `wardrobe/weapons/ornate-staff.json` (skull jewel) is only for Necromancer scenes.

---

## Field-name vocabulary (master inventory) — why field names must stay consistent

`data/art/_schema/field-vocabulary.json` is the **enforced**, authoritative registry of every
shared field name a piece can use, whether it's `overridable`, and which piece kinds own it. The
generator validates every field it loads from a `components` piece against this file — an unknown
field name is a hard error at generation time ("add it to field-vocabulary.json"), not a silent
typo. **When adding a new piece kind, reuse an existing registry name if the concept matches;
don't invent a synonym** (e.g. use `expression`, not `mood` or `face`, for facial expression text)
— if it's genuinely new, add it to the registry first.

| Field name | Overridable | Meaning | Owner |
| --- | --- | --- | --- |
| `description` | no | Catch-all content field for a simple, single-purpose piece | `wardrobe/*`, `backgrounds/*`, `heroes/*/armor,clothing,weapons,effects` |
| `editorial` | no | Overall shot framing/style line | `motion/*` |
| `breeze` | no | Ambient wind/movement flavor | `motion/*` |
| `body` | no | Torso/weight stance | `motion/*` |
| `head` | no | Head angle/tilt | `motion/*` |
| `pose` | no | Limb/hand positioning detail (also the *slot* name for the whole motion bundle — deliberately non-overridable so that name collision can never hijack it) | `motion/*` |
| `gaze` | **yes** | Where the eyes look | `motion/gaze/*` standalone pieces, or a literal inline string |
| `expression` | **yes** | Facial/emotional read | `motion/expressions/*` standalone pieces, or a literal inline string |
| `defaultGaze` | no (aliases to `gaze`) | The gaze a motion implies by default — literal text, or a path to a `motion/gaze/*.json` piece if the same default repeats across motions | `motion/*` |
| `defaultExpression` | no (aliases to `expression`) | The expression a motion implies by default — literal text, or a path to a `motion/expressions/*.json` piece if the same default repeats across motions | `motion/*` |
| `extras` | no | Freeform additive list — general tags that don't claim a reserved field name | `motion/*` |
| `mood` | no | A short tonal tag, distinct from `description` (currently excluded from generated output) | some multi-field `backgrounds/*` pieces |

**A `components.<slot>` value can be a literal inline string instead of a file path** — useful for
a quick final scene-level tweak, or for authoring an entire scene from scratch without any
reusable pieces at all (see the worked example below and `_sets/drakn-sisters/drakneta/5_Scenes/
drakneta-castle-spellcast.json`).

**A literal value can EXTEND the default instead of fully replacing it** — prefix it with `+`, e.g.
`"expression": "+a faint, knowing smile, teeth just barely visible."`. The fragment is appended
after whatever the default would otherwise have been (the motion's own `defaultExpression`/
`defaultGaze`, or another slot's value for that canonical field) instead of replacing it outright
— a plain literal or a piece reference (no `+`) is still a full replace, as before. This is for
tuning a scene from a proven, already-"validated" default (the same reuse philosophy as hair and
motion) by adding just the one small thing that's different this time, instead of re-authoring
the whole expression/gaze from scratch for a minor variation. See `_sets/drakn-sisters/drakness/
scene/drakness-elegant-casting.json` — `commanding-cast.json`'s own default expression ("composed,
commanding, lips softly together.") stays, with "a faint, knowing smile, teeth just barely
visible." appended after it.

**`"off"` empties a slot.** `"eye_effect": "off"` (any slot) leaves that slot empty, including any
default the generator would add, so the template's optional `?` line for it drops. Combat scenes use
it for heroes who do not cast.

**Worked example — overriding an expression** (`_sets/drakn-sisters/draknora/5_Scenes/draknora-dragon-flight.json`):

```jsonc
"components": {
  "pose": "data/art/motion/standing/side-profile-elegant.json",       // defaultExpression: "composed, serene; ..."
  "expression": "data/art/motion/expressions/intense/fierce-focused.json"     // expression: "fierce, intensely focused; ..."
}
```

Because the `expression` slot's own piece has a field literally named `expression` (a registry
`overridable` field), that value is registered as an override. When the `pose` slot's motion piece
is joined, its `defaultExpression` field — recognized via its canonical alias `expression` — is
replaced by the override: the generated `{{POSE}}` token reads "...off-camera into the distance.
**fierce, intensely focused; jaw set, a slight knowing curl; eyes locked on the threat.** one foot
forward..." instead of the motion's default "composed, serene...". No template change was needed.
Standalone expression pieces live in `motion/expressions/` (`composed-serene`, `alluring-confident`,
`composed-commanding`, `glamorous-confident` — one extracted from each repeated motion default —
plus `fierce-focused` as a genuinely new, contrasting option). Standalone gaze pieces live in
`motion/gaze/` (`focused-on-camera`, `eyes-to-camera`, `seductive-unpredictable` — each one
extracted because the exact same `defaultGaze` text was duplicated verbatim across 2-3 motions).
Gaze/expression text unique to one motion stays inline — extraction only happens for genuine,
verified duplication, not speculatively.

---

## Relationship to `data/cards/sovereign-dawn/` — the card ↔ art link

A card is **defined first in the codex** (`data/cards/sovereign-dawn/<category>/*.json`, validated by
`data/schemas/codex-schema.json`); the art is then built *for* that card. The two are separate pipelines with
separate schemas and **never both define the same attribute**. They meet at one link, keyed on `cardId`:

```text
data/cards/.../hero-drakness-thorne.json            data/art/heroes/drakn-sisters/drakness-thorne.json
  cardId: HERO_DRAKNESS_THORNE        <──────────     cardId: HERO_DRAKNESS_THORNE
  name, element, sex, race, class,    ──────────>     art: { palette, physique }   (look only)
  rarity, stats, abilities, lore                      (name/element/sex/race/class are PULLED from the card)
  art: { artIdentity: "data/art/heroes/drakn-sisters/drakness-thorne.json",
         portraitAsset / fullArtAsset }   <- references to rendered output (see C1 plan)
```

**Variants (finishes).** A card's `art.variants` lists its art editions; each entry names a `finish` (a key in
`_schema/finishes.json`: `shiny`, `holo`) and the scene card that produces it, which must carry the same `finish` and the same
`heroArt` (checked both ways by the validator, and an artId ending `-shiny`/`-holo` must set `finish`). The variant code is
`<collectionNumber>-<suffix>` (`SD-001-HOLO`), derived from the card, so the suffix is changed in `finishes.json` only. Cards are named
`<hero>-scene-signature-<finish>`. A **shiny** reuses the Signature with a prismatic `overrides.palette` and a sheen line; a **holo**
is authored (new pose, upgraded weapon piece, crown/mantle, grander effects, a closer companion, an `Ascension` video) and may carry a
`title` on the variant. Foil and holo shaders are applied in the client, not baked into the art.

- **The card owns** identity and mechanics: name, element, sex, race, class, rarity, stats, abilities, lore, companion.
- **The art identity owns** look: palette, physique, hairstyle. `gen_prompt.py` resolves `cardId` through
  `load_identity()` and pulls `name`/`element`/`sex`/`race`/`class` from the card, so they exist in exactly one place.
  A dangling `cardId` is a hard generation error.
- **An attribute both sides need lives on the card** and the art side reads it through the link (e.g. the card's `sex`
  decides female vs male physique; the validator checks the identity's physique shape agrees).
- **Dragons** link the same way (`cardId: UNIT_PYRAXIS`) and take `name`/`element` from their card; only the visual
  `description` lives in `data/art/dragons/`.
- **Test-bed heroes** (`angel-primes`) have no card by design: `testBed: true` plus their own `name`.
- A specific `_sets/` card can still deviate for one render via `overrides.palette` / `overrides.physique`.

### Adding a new card (the workflow)

1. Define the card in the codex. Validate: `python tools/validators/validate_data.py`.
2. Create its art identity (`data/art/heroes|dragons/…`) with `cardId`, then set the card's `art.artIdentity` to that path
   (the link must point **both** ways or the validator fails).
3. Join the hero to its set with `data/art/_sets/<group>/<slug>/_hero.json`
   (`{"identity": "<identity path>"}`; add `"castCategory": "Sisters"` or `"Angels"` for a likeness-cast member).
   The base sets then supply its cards; add only character-local cards under `data/art/_sets/<group>/<slug>/…`.
4. `python tools/generators/gen_prompt.py` → prompts; render in ComfyUI; record outputs in the card's `*Asset` fields.

### What the validator enforces (`tools/validators/validate_data.py`, a pre-commit/CI gate)

Schemas, per file class: gameplay cards → `codex-schema.json`; and in `data/art/_schema/`: `hero-identity`,
`dragon-identity`, `art-piece` (required fields vary by `kind`), `art-card` (the `_sets/` recipes), `set-hero`
(each `_hero.json`). Plus the rules JSON
Schema can't express: the card↔art link is bidirectional; every path a card references exists (the generator treats a
non-existent `.json` path as *literal prompt text*, so a typo would otherwise silently leak a file path into a prompt);
no two sources name the same prompt (and cards carry no `output`); `cardId`/`collectionNumber` are unique. `test_validate_data.py` mutation-tests all
of this so the gate cannot silently go dead. Areas with no fitting schema yet are listed as PENDING in its coverage
report. Current status and backlog: [`docs/STATUS.md`](../../docs/STATUS.md).
