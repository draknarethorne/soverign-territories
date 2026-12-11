# 2026-12-10: shared base sets for art sources

**Status:** active (the workflow stream's active plan since the December 10
transfer from the
[source-driven art pipeline plan](_archive/completed/2026-12-03-source-driven-art-pipeline.md),
archived on December 10 once its open items were transferred here or to
the holding [art open topics](2026-12-10-art-open-topics.md))

**Queue focus:** BS0, BS1e, BS1d

**Stream:** the workflow stream (Beacon leads).

**Design:** the [art base sets design](../design/art-base-sets.md) owns the
evidence, mechanism, bindings, selected decisions and open questions. This
plan orders the work; it does not restate the design.

## Outcome

Shared recipes live once in `data/art/_base_sets/human|female|male`. Each set
is defined by `data/art/_sets/<group>/<group>.json` (bases, divisions and
heroes) and keeps only its character-specific cards, which replace or extend
base recipes. Generation gives every composing hero the same recipes, so a
new shared file (for example Background Custom Basic) appears for every
hero with one refresh, and scaffolds stop copying recipes per hero.

## Boundaries

- Migrate one set and its workspace at a time, each with its own preview and
  approval. Tests and previews are not human acceptance.
- Per-hero copies are deleted as their set migrates. The user approved
  losing their git history on December 10 ("losing git history is fine when
  they are deleted").
- No renders. Workspace deploys follow the
  [workflow runbook](../../workflows/README.md)'s refresh and
  input-preservation rules (a default deploy keeps selected inputs).
- Preserve hand-curated hero values: a field that differs because of the
  character stays in the hero's card; drift is normalized to the newest style
  only with review of the changed prompts.

## Tasks

### BS0 Carried from the source-driven plan

- [ ] **P1 either** BS0 Workspace acceptance, transferred unchanged from
  WFP7 on December 10: verify actual physical paths, graph inputs, image
  prefixes, backups and idempotent rerun in each selected workspace; the
  user then inspects and tests the organized workspaces. Record actual
  acceptance and unresolved exceptions; tests or previews alone are not
  human acceptance. The Drakness Background Custom Basic refresh
  (December 9-10) is part of this review.
- [ ] **P2 you** BS0b Hero input photos, transferred unchanged from WFI1 on
  December 10: choose and set hero input photos from the Gallery selections
  once workspaces are organized: Angel Primes inputs, replacement of male
  placeholder photos, an original for each top-tier card (angels, sisters,
  bound heroes, dragons), resolving `inputs-changed` workflows and recording
  settled Primes. Use the supported `inputs` commands and the
  [original photos runbook](../art/original-photos.md); settle identity JSON
  before re-running Prime/Bare. Replaces finals I1, I2, 5b and the per-card
  photo steps. **Gate:** BS0 and the library stream's selections.

### BS1 Prototype in Sovereign Test (in progress)

- [x] Base expansion, set-file composition, replace and extends, with
  fixture tests and Sovereign Test prompts and workflows generated (design,
  prototype).
- [x] **P1 you** BS1a Review the Sovereign Test output, including Sarazin's
  replace and extends tests, and confirm the mechanism before any existing
  set migrates. Confirmed December 10 as the hero-level override.
- [x] **P1 you** BS1c Review the proposed unified recipe model (sex
  sections, cascading defaults, pose catalog, item lists, kits as hero
  values) in the [design](../design/art-base-sets.md#proposed-unified-recipe-model-review-draft-december-10)
  and answer its questions before BS2 or any migration. Rule 2 (eligibility)
  would also settle BS1b. Answered December 10; see the
  [review decisions](../design/art-base-sets.md#review-decisions-qa-december-10).
- [ ] **P1 either** BS1d Implement the unified model in the generator,
  limited to Sovereign Test and fixtures, with no set migrations. Steps:
  - One shared merge for pieces and recipes.
  - Sex sections and eligibility.
  - Cascading `_defaults.json`.
  - The pose catalog.
  - Item lists with audience filtering.
  - `when` trait filters read from the hero card, falling back to the
    identity `profile`, plus per-hero `include` and `exclude` lists
    ([later phases](../design/art-base-sets.md#later-phases-end-to-end-qa-rounds-7-to-9-december-10)).
  - Set profiles: the default recipe families a new hero gets
    ([round 10](../design/art-base-sets.md#landscape-review-round-10-december-10)).
  - Sovereign Test fixtures covering every phase:
    - a 6_Finish base
    - a wardrobe and a scene base with a hero adaptation
    - a scene-linked video with family defaults
  - A parity check: the prompts resolved from a factored tree must match
    today's.

  Any schema change needs the user's approval first.
- [x] **P2 either** BS1b Decide exclusion (how a set or hero declines a base
  recipe). Selected in round 9: `when` filters plus `include` and `exclude`
  lists. The test is part of BS1d.
- [ ] **P1 you** BS1e Second design re-review before BS1d: check the whole
  model, including the
  [landscape review](../design/art-base-sets.md#landscape-review-round-10-december-10)
  decisions, for over-complication or over-simplification. Source: "we just
  need to do a second re-review before we move ahead."
  - [x] Beacon's first pass (December 10). It found seven simplifications
    (S1 to S7) and four over-simplifications (O1 to O4); see the
    [self-review](../design/art-base-sets.md#bs1e-self-review-first-pass-december-10).
  - [ ] An independent review by an agent without this session's context,
    following the
    [review brief](../collab/2026-12-10-art-base-sets-review/README.md).
    The user picks the reviewer (Harbor or a fresh Beacon).
  - [ ] The user decides S1 to S7 and O1 to O4, plus the Bound 0_Edit
    timing (S3) and the creature split among the 15 heroes (O1).
  - [ ] Write a one-page authoring reference (every key, its level and its
    merge rule) for the agreed model before BS1d starts.

### BS2 Remaining analysis

- [ ] **P2 either** BS2a Per-field intent/drift pass for 4_Wardrobe and
  5_Scenes; decide standard versus character outfits and whether scenes
  have standard recipes. Include the two December 9 outfit-proof deltas:
  the celestial pattern (Female uses `alpha-reference-human`, the sisters
  `bare-human`) and makeup (Female `soft-natural`, hero Prime
  `dewy-skin-no-makeup`). This supersedes WFC3's per-hero outfit rollout,
  including the outfits still pending for the other 19 heroes and male
  Angel Prime outfits. Generated outfits keep one pose group per 1_Alpha
  folder (`validate_data.check_alpha_groups`).
- [ ] **P2 either** BS2b Place the 30 recipes excluded from bases (per-set
  bases or per-set values, for example the sisters' celestial armor).
- [ ] **P2 either** BS2c Inventory the remaining physical-file consumers:
  scaffolds (`scaffold_angel_library`, `scaffold_alpha_poses` and others
  that scan `_sets/<group>`), audits and `check_kits`. Known scaffold debt:
  `scaffold_hero_core.alpha_chain` creates Barefoot/Heels cards with
  `pose-female-human.txt`, whereas the repo uses
  `footwear-preserve-reference-human.txt`; fix it or retire the scaffold.
- [ ] **P3 either** BS2d Edit-series tuning, transferred from WFC1 on
  December 10; the recipes now live in base sets. Background and Cleanup
  should keep as much of the original person as possible (including
  expression, which some outputs lose), changing only the selected
  attributes such as hair, eyes, bust and body. Review the Edit-series
  template inconsistencies. Add a shared face custom policy to the
  `edit-custom-<family>-<target>` suite with a reusable base that keeps the
  incoming face, expression and hairstyle more reliably. Decide which base
  piece it extends (`preserve-face-expression-makeup.json` is selected; the
  user edited `preserve-face-makeup.json` as a trial patch), whether
  hairstyle belongs in `hair_policy`, and how Background, Deluxe and Pose,
  which select no face policy, render it. Source: December 4 Edit-series
  tuning chat. **Gate:** the user's tuning session and base-piece decision.

- [ ] **P2 either** BS2e Drift cleanup after the unified model works,
  incremental and prompt-compared; the
  [review decisions](../design/art-base-sets.md#review-decisions-qa-december-10)
  own the rules. Tasks:
  - Retire the 11 duplicate outfit cards and swap their references.
  - Rename the `robe`, `cowgirl` and `yoga` outfit folders to their items.
  - Tag the 24 untagged garments before the full catalog turns on.
  - Merge `footwear` and `legs_feet` into one feet-only slot, and review
    the hosiery piece.
  - Give each Prime, Bare and Footwear folder one frame, folding the 41
    frame-changing pose variants.
  - Review, one at a time, any pose or garment text that carries details
    needed to drive the render.
  - Add the neutral `ownChest` key detail (bust for female, chest for
    male). Converge the 7 `ownBust`/`chest` Edit recipes, the 6 custom-edit
    pairs, the male ordered Prime and `enhance-pose` onto shared recipes.
  - Retire the 32 experiment variants in 2_Studies (previewed deletion).
  - Rename the generic heroes from `female` and `male` to Evette and Kris.
- [ ] **P2 either** BS2f Later-phase rollout after each set migrates, one
  family at a time. For each family:
  - curate its base by character type
  - add `when` filters and drop the per-hero `include` lists
  - converge rotation picks onto the base

  Each step shows a dry-run diff and a count of added and removed
  workflows for the user's approval. Signature recipes and her own pieces
  are never touched. Source: rounds 7 to 9 of the
  [design](../design/art-base-sets.md#later-phases-end-to-end-qa-rounds-7-to-9-december-10).

### BS3 Bindings in the set file

- [ ] **P2 either** BS3a `comfy_workflows.hero_homes()` reads set files
  instead of scanning generated prompts.
- [ ] **P2 either** BS3b Derive `heroArt` from the set file and remove it
  from cards as each set migrates; move divisions from
  `_settings/groups.json` into set files.
- [ ] **P3 either** BS3c Retire `_kits` with their scaffolds once their
  curation hints are harvested into the first `when` filters (selected in
  round 9). Migration reads existing cards, not kits, because the kits are
  out of date.
- [ ] **P3 you** BS3d Placeholder: normalize hero identity file naming.

### BS4 Refresh-speed prerequisites

- [ ] **P2 either** BS4a Speed up refresh before full catalogs multiply
  sources about 3.9 times; decide whether each workspace installs every
  generated workflow or a selection. Baseline: a no-change full refresh
  takes 8.6 minutes (prompts 3.0, make 0.9, deploy 4.4); evidence is in the
  archived plan's
  [refresh speed](_archive/completed/2026-12-03-source-driven-art-pipeline.md#refresh-speed-december-9)
  section. Options, measured cost first:
  - Prompts: skip unchanged sources using per-prompt dependency records
    (source, assemblies, templates and settings read), so moves and
    re-references stay correct. Defaults built into code are the stale-hit
    risk. Medium effort.
  - Deploy in large workspaces (about 1 minute for Angel Primes, Qwen):
    compare only files whose repo graph changed, or size and modification
    time first. Medium effort.
  - One deploy per workspace for all engines instead of one per engine,
    keeping per-engine labels and timings. Small-to-medium effort.

### BS5 Migrate set by set

- [ ] **P2 either** BS5a For each set in the agreed order: add its set file,
  preview the prompt changes against current output, review drift
  normalization, delete per-hero copies that bases now provide, refresh and
  deploy with inputs preserved, then record the user's acceptance. Drakness
  deletes her Background Custom Basic copy when Drakn Sisters migrate.

### BS6 Arrival and non-human coverage (round 10)

Decided in the
[landscape review](../design/art-base-sets.md#landscape-review-round-10-december-10).
Each step is prototyped in ignored `tmp\` with parity first; schema
changes need the user's approval.

- [ ] **P2 either** BS6a Card-driven card art: one recipe per card
  category expands over the matching gameplay cards, replacing the 174
  Sovereign Dawn stubs; a new gameplay card gets art automatically.
- [ ] **P2 either** BS6b One shared element table (magic colour, effects
  flavour, lair, hoard, domain background) read through tokens; it absorbs
  the card-art `elements` table and the `scene-recipes.json` domain rules.
- [ ] **P2 either** BS6c Elder Dragons on a `dragon` base driven by the
  element table, keeping only each dragon's own pose and effects flavour.
- [ ] **P2 either** BS6d Trait validation: every trait a set's filters or
  profile use must resolve from the card or the identity `profile`.
- [ ] **P3 either** BS6e Pets and companions: companion pieces from the pet
  and dragon identities, and art links for the 10 pet unit cards.
- [ ] **P3 you** BS6f The 15 Epic and Legendary heroes: art identities and
  card traits (sex, race, class) so they join as photo-likeness heroes.
  At least three are creatures (Leviathan, Granite, Stone Sentinel; Titan
  unclear) and need the text-to-image route instead (self-review O1).
- [ ] **P3 either** BS6g Give the Sovereign Territories brand set a role.

## Transfers in (December 10)

From the archived
[source-driven art pipeline plan](_archive/completed/2026-12-03-source-driven-art-pipeline.md),
which keeps the original records:

| Source | Destination | Note |
| --- | --- | --- |
| WFP7 workspace acceptance | BS0 | Unchanged |
| WFI1 hero input photos | BS0b | Unchanged; gate now BS0 |
| WFC1 Edit-series tuning | BS2d | Recipes now live in base sets |
| WFC2 JSON editor | [AT6](2026-12-10-art-open-topics.md) | Backlog |
| WFC3 per-hero outfit rollout | BS2a, BS5a | Superseded by base-set catalogs |
| Refresh-speed options | BS4a | Options copied with baseline |
| Celestial and makeup drift | BS2a | From the WFP4 outfit proof |
| `scaffold_hero_core` footwear template | BS2c | Scaffold debt |
| Other follow-ups | [AT1-AT9](2026-12-10-art-open-topics.md) | Tokens, silk-crouch, denoise, reviews, git, watcher, codex |

## User source (verbatim, December 10)

```text
So - it's a larger problem and tbh - you've filled the gap for me when you
generate the files that are essentially duplicated in all phases across all
_sets, either with scaffolding or some other approach.  We've got an
inheritance model that uses extends for places to re-use art, but what we
didn't do is setup something like a central _set that basically every hero
would get during generation phase, in addition to any "character specific"
.json files in a _set ... so let's step back and think about what if we have
the concept of _base_sets/human-set (where all the standard human .json
files would go that show up in all human workspaces) _base_set/female-set
which added the (female .json files we currently duplicate, but not always
consistently across all female set), _base_set/male-set (for males ones
where we do have some) and for a workspace _set you could specify one or
more _base_sets to inherit from as well as adding in custom ones for each
character that were unique.  We have the concept of _kits (which I don't
even know how they are used but are a little overly complicated) ... but
instead of the scaffolding creating all the duplicative items somewhat
inconsistently - we'd have a few _base_sets where if I put in items, the
generation would populate them across all the _sets that are composed of
those _base_sets along with their custom ones ... that would have solve the
Outfits problem where we need to create duplicate copies of all the .json
files and it's only a few things within the .json files that change and all
of that could be handled during generation and things would be much more
consistent across angel-primes, drakn-sisters, sovereign-females ... now
that might be complicated with angel-primes which has males and females ...
so we'd need to understand whether a character is a male or female in terms
of which _base workflows to generate ... but then, if I added the new
custom-basic.json into the _base_set/human-set or female-set it would show
up everywhere through generation.  Just a thought ... this would need to be
a new plan and not part of this plan or work ... but we could ideate on it
here and start to form up a new plan which I think could dramatically
simplify things - while then allowing a _set to really define the character
specific .json items to include and for things like 0_Edit, 1_Alpha,
2_Studies and 3_Layers they would likely be common across everyone and we'd
still have some standard 4_Wardrobe, 5_Scenes and 6_Finish that were also
common across all - but in 4 and 5 is where I think most of the character
specific .json file would live.

So - my first feedback is that for a new _set ... I'd still like to see it
defined in the _sets directory - like _sets/sovereign-test and in that
directory the .json would exist under that name sovereign-test.json and
that's where you'd define the bases and heroes within that set or we'd allow
the directory names underneath to do what they do today.  Reason is that if
I did want to add in custom ones - like we will with others ... and we
should for sovereign-test to verify how a _set specific .json file works
alongside a _base_set version and how replacing or extending a specific
workflow in a _base_set is working (before we migrate any existing _sets). 
To start, we won't have any _set specifics for sovereign-test and just the
.json file.  But this raises a few other questions about where a workspace
is defined, how it's tied to a set and how characters in existing _set are
linked to their "art"?  I like what you've done in terms of the binding
things but want to make sure that other bindings and such are duplicated in
workspaces or how things work today and we can clean-up as we do this
refactoring.
```
