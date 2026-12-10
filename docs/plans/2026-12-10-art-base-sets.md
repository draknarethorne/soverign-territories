# 2026-12-10: shared base sets for art sources

**Status:** active (the workflow stream's active plan since the December 10
transfer from the
[source-driven art pipeline plan](2026-12-03-source-driven-art-pipeline.md),
which is now holding)

**Queue focus:** BS0, BS1a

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
- Per-hero copies are deleted as their set migrates. Loss of their git
  history is a proposal awaiting the user's confirmation (design, open
  questions).
- No renders. Workspace deploys follow the source-driven plan's refresh and
  input-preservation rules.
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

### BS1 Prototype in Sovereign Test (in progress)

- [x] Base expansion, set-file composition, replace and extends, with
  fixture tests and Sovereign Test prompts and workflows generated (design,
  prototype).
- [ ] **P1 you** BS1a Review the Sovereign Test output, including Sarazin's
  replace and extends tests, and confirm the mechanism before any existing
  set migrates.
- [ ] **P2 either** BS1b Decide exclusion (how a set or hero declines a base
  recipe) and add a test.

### BS2 Remaining analysis

- [ ] **P2 either** BS2a Per-field intent/drift pass for 4_Wardrobe and
  5_Scenes; decide standard versus character outfits and whether scenes
  have standard recipes.
- [ ] **P2 either** BS2b Place the 30 recipes excluded from bases (per-set
  bases or per-set values, for example the sisters' celestial armor).
- [ ] **P2 either** BS2c Inventory the remaining physical-file consumers:
  scaffolds (`scaffold_angel_library`, `scaffold_alpha_poses` and others
  that scan `_sets/<group>`), audits and `check_kits`.

### BS3 Bindings in the set file

- [ ] **P2 either** BS3a `comfy_workflows.hero_homes()` reads set files
  instead of scanning generated prompts.
- [ ] **P2 either** BS3b Derive `heroArt` from the set file and remove it
  from cards as each set migrates; move divisions from
  `_settings/groups.json` into set files.
- [ ] **P3 you** BS3c Placeholder: decide what `_kits` still provide, then
  fold the remainder into set files or retire them with their scaffolds.
- [ ] **P3 you** BS3d Placeholder: normalize hero identity file naming.

### BS4 Refresh-speed prerequisites

- [ ] **P2 either** BS4a Prompt dependency tracking and faster deploy
  comparison (owned as options in the source-driven plan) before full
  catalogs multiply sources about 3.9 times; decide whether each workspace
  installs every generated workflow or a selection.

### BS5 Migrate set by set

- [ ] **P2 either** BS5a For each set in the agreed order: add its set file,
  preview the prompt changes against current output, review drift
  normalization, delete per-hero copies that bases now provide, refresh and
  deploy with inputs preserved, then record the user's acceptance. Drakness
  deletes her Background Custom Basic copy when Drakn Sisters migrate.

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
