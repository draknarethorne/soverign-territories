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

Shared recipes and defaults live once in `data/art/_base_sets`. Each set
is defined by `data/art/_sets/<group>/<group>.json` (bases, divisions and
heroes) and keeps its character-specific cards, which replace or extend
base recipes or stand alone. Generation discovers new shared files and
applies their compatibility rules to every composing hero; scaffolds are
retired in Phase 1.
The [governing principle](../design/art-base-sets.md#governing-principle-add-once-generate-where-it-belongs)
now applies across the workflow system: shared sources select characters
by workflow/folder traits, while character-local sources remain local.
No per-character recipe subscription lists. Component compatibility is
advisory and cannot veto an eligible workflow.

The work runs in [two phases](../design/art-base-sets.md#two-phases-december-12)
(December 12):

- **Phase 1** (BS1e v3 through BS1d, BS2c, BS3c and the migration part of
  BS2f) changes the mechanism, not the content. It converts, gets
  generation, deploy and publish working, and retires all scaffolding.
- **Phase 2** (BS7) changes content deliberately: layer ownership, names
  and tags, and named character looks.
- **Workflow V2** (BS8, after the base-set work) adds runtime-choice
  workflows generated from the same art data. Phase 1 lays its
  [groundwork](../design/art-base-sets.md#workflow-v2-groundwork-december-14)
  but does not build it.

Phase 1 is not closed until every family has migrated and no scaffolding
remains.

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
  - December 15: the user authorized activating Sovereign Test and adding
    Sarazin while preserving existing workflows. A targeted add-new deploy
    installed 1,791 workflows; all 2,098 pre-existing workspace files were
    unchanged by SHA-256. Status reported 1,791 aligned and zero stale or
    missing; an add-new rerun preview kept all 1,791. The workflows reference
    `Sarazin_Qwen_Alpha_2_Bare_00001_.png`, absent from the workspace input;
    photo selection and a render remain open. No Nizaras deployment or human
    acceptance is claimed. The workspace is home to the whole test set, so
    unfiltered refresh/deploy can include Nizaras; target Sarazin explicitly.
  - December 15, current generator (not v3): compare before removing
    per-hero cards, review changed prompts and custom policies, preserve
    exceptions, then check generated output. Repeat for the remaining sets
    one at a time with approval, not a blanket migration.
    - Female: removed 838 covered cards; retained 156 including six Edit
      showcases. Adopted shared Edit and Prime variants and identity-driven
      outfit frames. Sovereign Test accepts Female for verification; the
      initial deploy preserved all 2,013 non-Female files by SHA-256.
      The restored showcases were later aligned in Sovereign Test before the
      home-workspace deployment.
    - Male: 42 equivalent cards removed, 30 later-stage cards kept. The
      121 additional prompts exposed sex-specific wording. Corrected 11 hair,
      14 head and two Custom Edit recipes in the male base for Male and
      Nizaras. Female's 1,165 prompts were unchanged by these corrections.
      Repository generation only for Male and Nizaras; not visual acceptance.
    - Subsequent Edit tuning: the six local Female showcases extend the
      shared task, result and wearing policies (18 suffixes). Sarazin uses
      the shared text directly. All six male Custom recipes keep the input
      outfit. Only Female and Sarazin Edit Custom updates are selected for
      Sovereign Test; no home workspace changes or renders.
  - December 15 baseline deployment: the user deployed Female, Angel Primes
    and Drakn Sisters to their home workspaces after reviewing the previews.
    Fresh dry runs report Sovereign Females 2,091 aligned, Angel Primes 8,459
    aligned, Drakn Sisters 5,673 aligned, and Drakness 1,849 aligned. The
    expected staged scenes remain excluded (92 Angel, 20 Sisters, 2
    Drakness); no workflows were pending. These are installed-structure
    checks, not render or human visual acceptance.
    - Angel Primes and Drakn Sisters negative-list updates were generated and
      deployed (286 and 200 prompt updates respectively; Drakness had 20
      prompt updates). Sovereign Test Female/Sarazin updates were also
      deployed and reconciled.
    - The 45 changed Sovereign Females `zz_` workflows were pulled into the
      repository custom mirror. The pull normalized Save prefixes, backed up
      the two affected workspace workflows, and a fresh pull dry run reported
      210 custom workflows aligned. The 209-file `zz_Workflows` pilot has not
      yet been regenerated with the filename-naming prototype.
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
  limited to Sovereign Test and fixtures, with no set migrations. The
  changes are specified as G1 to G17 in the
  [design](../design/art-base-sets.md#generator-changes-required-before-migration-december-12)
  (schema, validator, generator and proof per attribute); that table
  supersedes the older step list below where they differ. As Phase 1
  (December 12), BS1d continues past the fixtures through Harbor's steps:
  - 1c: G1 to G17 in small modules, with the provenance line and the
    identity-fallback proof;
  - 1d: parity on the whole tree;
  - 1e: migrate, then deploy and publish every family after the entry
    checklist;
  - 1f: retire all scaffolding (G15);
  - 1g: a short bug burn-down and the Phase 2 candidate report.

  Each migration is still previewed and approved per set. Phase 1 exit
  criteria:
  - parity on every set with no unsettled difference;
  - a reviewed deploy dry run, then deploy, refresh and publish for all
    families;
  - scaffolding, launchers, help and menu entries, scaffold tests,
    `check_kits` and `_kits` removed;
  - the new-character, new-recipe and new-pose proofs pass with zero
    character files;
  - a provenance line in every output's log, and the identity-fallback
    proof passes;
  - the Phase 2 candidate report produced.

  Steps:
  - One shared merge for pieces and recipes.
  - Sex sections for field overrides; explicit `when` for eligibility.
  - Cascading `_defaults.json`.
  - The pose catalog.
  - Item lists with audience filtering.
  - `when` trait filters read from the hero card, falling back to the
    identity `profile`. The December 11
    [trait-driven design](../design/art-base-sets.md#trait-driven-selection-december-11)
    supersedes include/exclude subscription lists and set profiles.
  - Character-local standalone/replace/extends recipes remain owner-only.
    Incompatible components warn without vetoing an eligible workflow.
  - Sovereign Test fixtures covering every phase:
    - a 6_Finish base
    - a wardrobe and a scene base with a hero adaptation
    - a scene-linked video with family defaults
  - A parity check: the prompts resolved from a factored tree must match
    today's.

  Any schema change needs the user's approval first.
- [x] **P2 either** BS1b Decide exclusion (how a set or hero declines a base
  recipe). Selected in round 9: `when` filters plus `include` and `exclude`
  lists. Superseded December 11 by workflow/folder trait selection and
  owner-local recipes, without subscription lists. The test is part of BS1d.
- [ ] **P1 you** BS1e Second design re-review before BS1d: check the whole
  model, including the
  [landscape review](../design/art-base-sets.md#landscape-review-round-10-december-10)
  decisions, for over-complication or over-simplification. Source: "we just
  need to do a second re-review before we move ahead."
  - [x] Beacon's first pass (December 10). It found seven simplifications
    (S1 to S7) and four over-simplifications (O1 to O4); see the
    [self-review](../design/art-base-sets.md#bs1e-self-review-first-pass-december-10).
  - [x] An independent review by an agent without this session's context,
    following the
    [review brief](../collab/2026-12-10-art-base-sets-review/README.md).
    Two reviewers answered on December 11 (Harbor agent-503232aea58b and
    agent-839b52336d09) against `3dca0d4cd1`; both rebuilt the prototype
    and reproduced its totals, and both simulated a new set.
  - [x] The user decided the reviewers' questions (December 11): missing
    traits warn per character and fail `--check` for cast sets; unknown
    `when` values are errors; outfit folders lose their female gates and
    only truly sex-specific items carry `sex`; the Bound take the base
    (superseding "Bound stays light") after base wardrobe defaults split
    by sex; an explicit pose `when` selects; `fill` keeps the default and
    flags "should curate"; videos follow their scene, including borrowed
    scenes; two owners sharing to one character give two outputs;
    proposal-only heroes get 0 selections; Sovereign Test's 27 tuning
    variants retire; tooling keys on identity with globally unique slugs.
    Recorded in the
    [brief](../collab/2026-12-10-art-base-sets-review/messages/20261211T044420Z-agent-988b0aa1a698-review-brief.md#user-decisions-on-the-reviewer-questions-relayed-by-beacon-agent-988b0aa1a698-2026-12-12t001000z)
    and the design.
  - [ ] **P1 either** Apply those decisions in the prototype (v3) and
    rebuild: sex-split base wardrobe defaults, binding pose
    `when`, video-follows-scene with shares, identity keys and slug
    uniqueness, vocabulary errors, orphan-piece warnings and one
    "uses the shared X" note per character for an absent own file
    (December 12, superseding "misspelt piece is an error"), required
    traits declared per base and set (Sarazin and Nizaras get an element
    and a class), honest fallback names (split `heels/signature` from
    generic `heels/stiletto-pumps`), warnings grouped by cause,
    `traits_model.py` in the command chain, non-applicable
    reporting and 0
    selections for proposals. Also the Angel set defaults for wings and
    elemental drift with element-keyed shared fallbacks, and remove
    `simulatedTraits` (simulated characters
    use labelled identities). Add the
    [goal #1 acceptance](../design/art-base-sets.md#independent-review-decisions-december-11)
    proofs (base item to both sexes, a new character with only its
    identity and one `_hero.json`, on a generic set and on `angel-primes`,
    new pose, local override, named share),
    each counting the character files it touched.
    Then refresh the design's measured results. Phase 1 only (December
    12); also:
    - **Table-driven scenes (G16, Harbor's step 1b).** The 85 character
      scene files made from `_settings/scene-recipes.json` (domain 32,
      duty 22, quiet 21, craft 10) become base or set scene recipes. They
      look up their fields by element, class and identity
      `profile.alignmentRank` at generation, and they keep today's reach
      per set. Prove byte-identical regeneration, then delete the files.
      Report the one Angel without a quiet scene, and say for each of
      `celebration`, `realm` and `haunt` whether it gets a recipe or is
      recorded as unused.
    - **Retirement checks.** Account for every `_kits` value (in the
      identity, in the converted tree, or listed as stale). List the
      custom policy pieces that no converted recipe references.
    - **Absorbing repetition (bounded, last).** Only after parity passes,
      absorb the about 545 repeat-only character files into set or
      element-keyed set defaults. This covers exactly identical values
      only, keeps prompts byte-identical and lists every absorbed file.
      Anything needing judgment goes to the Phase 2 report, and the step
      stops if it threatens the scope. Report its overlap with the 85
      scene files.
    - **Explained parity (December 12).** Expected changes are not
      pre-listed. The parity report sorts every changed, added, removed
      or moved output by cause, with counts and samples, and an
      unexplained change is a bug.
    - **Hero pieces and identities (December 12).** Gaps found in v2,
      which reads `data/art/heroes` but never checks or rewrites it:
      - apply the rename map to identity files and hero-piece references
        too;
      - run the orphan-piece warning over the 717 hero pieces (19 are
        unreferenced today: 11 Angel `elemental-aura.json` and 8 weapons);
      - ~~apply the decided Evette and Kris rename of the generic `female`
        and `male` heroes, which v2 left out~~ (reversed December 14: the
        generic heroes keep `female` and `male`; the next prototype
        revision drops the v3 rename. The identities are
        `heroes/sovereign-females/female.json` and
        `heroes/sovereign-males/male.json`, with 1,147 references today);
      - check that Sovereign Test `nizaras` and Drakn Bound
        `nizaras-featherstone` meet the slug-uniqueness rule;
      - in the G15 accounting, show that the hero pieces the scaffolds
        wrote stay as data.

      The 30 Sister celestial wrappers are identical except for their own
      `varsFrom` design file. Approved for v3 (December 12): fold them
      into one shared frame that reads
      `{HERO_DIR}/armor/celestial-design.json`, keeping each Sister's
      design file. Any prompt change is reported by cause in the parity
      report.
    - **Element variety evidence.** Keep v2's gating, and report how many
      pieces each element and each character receives, for the per-piece
      review of the 41 element-gated Sister pieces. That review is now a
      separate item after v3, under the variety-first rule.
    - **v3a built (December 12, scratch `tmp\prototype-v3a`).** All 16
      v3a items are applied. The chain exits 0 (695 s), all proofs hold
      and `--check` reproduces 54,355 selections with no errors.
      - 4,188 prompts are byte-identical; 262 differ, each with a cause
        (247 men getting a proposed combat-boots default, 15 Kris
        outputs with the rename and the boots).
      - Celestial: 40 wrappers become 4 shared frames, with Sister
        prompts unchanged.
      - Rename map: 291 entries, with 0 broken identity or hero-piece
        references.
      - User decisions (December 12, recorded in the design's decisions
        table, "v3a follow-ups"):
        - combat boots are the male default;
        - the 73 untagged items are tagged `female` in v3b;
        - the Sovereign Test traits are accepted;
        - the wing and drift fallbacks stand as proposals;
        - the `sovereign-*` sets are not cast sets;
        - the Bound piece folders are renamed to their slugs;
        - the 3 base videos retire.

        v3b applies the tagging, the folder renames and the video
        retirement.
    - **v3b built (December 12, scratch `tmp\prototype-v3b`).** The chain
      exits 0, `--check` reproduces 51,927 selections with no errors, all
      15 proofs hold and 0 differences from production are unexplained.
      - The table-driven scenes (G16) cover 86 files (quiet is 22, not
        21; no Angel lacks a quiet scene), and all 86 regenerate
        byte-identically.
      - Of 1,609 kit values, 1,554 are found and 55 are listed as stale.
      - 38 of the 69 custom policies are unreferenced.
      - The scaffolding inventory has 37 files.
      - Absorption removed 476 repeats (410 wings and drift entries, plus
        66 removed with the scene files), against Harbor's estimate of
        about 545. 352 Angel wing repeats outside the default folders
        went to the Phase 2 candidates.
      - Only 17 of the 73 items were tagged `female` (30 were already
        male; 24 stay neutral).
      - Decided (December 12; design table, "v3b follow-ups"); the work
        is in v3c below.
  - [x] **P1 either** v3c (prototype only, scratch): apply the v3b
    follow-ups. Explained parity and `--check` must still pass.
    - Add shared fallbacks so a new Angel without signature pieces still
      gets the blessing, domain and garden table scenes. Existing Angels'
      prompts must stay identical; for a new Angel, prove reach with a
      simulated character.
    - Convert celebration (32 files), realm (50) and haunt (10) to table
      recipes by the G16 mechanism. Every converted card must regenerate
      byte-identically; restore and report any that do not.
    - Extend the Angel wings default to showcase, glamour and themes, only
      where the prompts stay identical (352 repeats). Leave any that would
      change for Phase 2.
    - Keep `scenePicks` as the only home for each character's scene picks.
      Prove that no pick duplicates an identity `default*` field or a
      scene-table value; report any overlap instead of copying it.
    - **Verified December 12** in fresh scratch
      `tmp\prototype-v3c-accepted`: the documented chain passed, explained
      parity had 0 unexplained changes, `--check` reproduced 51,927
      selections with no errors, and naming and drift checks passed.
      All 92 converted outputs (32 celebration, 50 realm, 10 haunt) retained
      their IDs and card payloads; there were 0 mismatches, restorations or
      added outputs. Scene picks hold 136 celebration, 100 realm and 20 haunt
      values, with 0 identity-default or table-value overlaps.
    - The identity-only Angel proof gets all three fallback scenes with
      shared white wings and no character scene picks; absent hero-only
      wearing, headwear and jewelry are omitted. Only the `showcase` wing
      default passed the unchanged-card test; `glamour` (22 differences) and
      `themes` (1,084) were rejected and remain outside Phase 1.
      The [prototype README](../../prototypes/art-workflow-sources/README.md#v3c-decisions-applied)
      and [design result](../design/art-base-sets.md#v3c-prototype-result-december-12)
      record the implementation detail and evidence.
  - [x] **P1 either** v3d (prototype only, scratch): add a read-only
    HTML audit so the user can review the conversion and inspect files by
    hand. It must show output deltas, fixes, misalignment kept for Phase 2,
    and a reason for every production source file.
    - **Verified December 13** in fresh scratch `tmp\prototype-v3d`: the
      chain passed (1,161 s), with 0 unexplained parity changes and 51,927
      selections reproduced by `--check`. `v3d_audit.py` wrote
      `_analysis\audit\index.html` and 72 character pages from complete
      delta rows. All 13,814 file rows have a reason; one, the male
      `alpha-prime-ordered-crouch.json` dropping `eye_neg` and `skin_neg`,
      is flagged for prompt review. Browser check: the index, the Drakness
      page, lazy tables, filters, links and JSON diffs rendered.
    - Human review of the audit is pending: the
      [prototype README](../../prototypes/art-workflow-sources/README.md#v3d-audit)
      lists the sections. Method (December 14): the user reviews every
      flagged item plus representative samples per disposition; the
      other rows are accepted on their stated reasons. It may be done on
      the refreshed v3e audit instead.
  - [x] **P1 either** v3e (prototype only, scratch): the last prototype
    pass before BS1d, applying the
    [Phase 1 decisions](../design/art-base-sets.md#phase-1-decisions-december-14).
    - Drop the Evette and Kris rename; stop the converter rewriting free
      text in `notes` to `prompts/_archive/...` paths.
    - Negative lists use the list rule, with `"{{BASE}}"` written where
      today's append is relied on, so settled prompts stay identical;
      apply only the approved male crouch removal. Report other
      negative-prompt candidates (exact source, affected outputs,
      before/after) for case-by-case review; apply none.
    - Prove that a new recipe, a new character (identity plus one-line
      `_hero.json`) and a new pose each propagate with zero character
      files, and that one choice resolved alone gets the same prompt and
      full output path as the static batch (declared sibling set).
    - Confirm the kit-value and scaffold accounting from v3b still holds.
    - Refresh explained parity and the audit; 0 unexplained deltas and
      `--check` must still pass.
    - Result (December 14): full chain passed on `tmp\prototype-v3e`
      (`pipeline_model` 1,257 s; `--check` reproduced 51,927 selections),
      0 unexplained rows. `shareWith` replaces `character`; 58 leaked
      scratch paths and 6 rewritten notes are now 0; pose-variant files
      went from 42 to 4. The 4 kept are `alpha-bare-figure-*` (slot order
      only) and `alpha-outfit-silk-crouch` (expands on its own). The
      folds use the prototype-only `posed.<pose>` overrides. The
      approved crouch change reaches 23 males. Three
      negative candidates and ten drift questions are listed, not
      applied; one alias (`when.sex` `Female` to `female`) is
      normalized. All four propagation proofs hold. See the
      [prototype README](../../prototypes/art-workflow-sources/README.md)
      and the audit's "v3e decisions" section; human review is next.
  - [ ] **P1 either** Turn the reviewers' "before tooling" lists into the
    BS1d entry checklist: one reviewed migration-decision file the
    generator never reads; split `pipeline_model.py`; an error/warning/info
    specification; a deploy rename map for the 186 removed or renamed and
    109 moved outputs; record output counts per workspace (December 14:
    each workspace gets the full eligible static catalogue, no allowlist
    or cap; scale 12,839 to 49,140 outputs); the arrival path for a new
    character (workflows need only the identity with traits and one
    one-line `_hero.json` holding its identity link; photos are for
    rendering; group and workspace entries are for deploy and should be
    derived from the set where possible); and the set-name
    consumers (`identity_audit.py`, `codex_drift.py`, `people_gallery.py`,
    `likeness_library/rendering.py`, `dragon_companions.py`).
  - [ ] **P1 either** Add the five
    [Workflow V2 groundwork](../design/art-base-sets.md#workflow-v2-groundwork-december-14)
    constraints to the BS1d entry checklist (December 14): choices stay
    declared data; one side-effect-free assembler returning the prompt
    and the full output path (directory, choice subdirectory and
    filename); output paths derived from the declared choices, with the
    sibling subsection rule applied against the declared sibling set so a
    runtime choice matches its static twin; stable slot names; and
    template selection in one place. They shape how
    Phase 1 is built and add no V2 feature. Also drop the v3 Evette and
    Kris rename from the next prototype revision.
  - [ ] **P2 you** After v3, review the 41 element-gated Sister pieces one
    by one using v3's variety report. Rule (December 12): variety first.
    Gate a piece only when it is truly element-, character- or
    set-specific and unique, so restrictions do not starve characters of
    choices.
  - [ ] Reconcile remaining S1 to S7 and O1 to O4 questions against the
    December 11 direction; subscription/profile proposals are superseded.
    The Bound depth is decided (above). December 14: a shared `creature`
    base is the future home of Leviathan, Granite and Stone Sentinel;
    Titan stays open with BS6f. Remaining edge cases follow the design's
    [decide when a set needs it](../design/art-base-sets.md#decide-when-a-set-needs-it)
    rule rather than up-front design.
  - [x] **P1 either** Write a one-page authoring reference (every key, its
    single owner and spelling, its legal levels and its merge rule) for
    the agreed model. A hard BS1d entry gate (December 14). Include the
    new-character arrival path (identity plus one-line `_hero.json`) and
    the rule that other character files are optional (only for unique,
    extended or adapted pieces). A real conflict it finds goes to the
    user as one concrete question. Draft written December 14:
    [authoring reference](../design/art-base-sets-authoring.md). No
    unresolved conflict; its known gaps feed v3e.
  - [x] Review the
    [generator changes G1 to G17](../design/art-base-sets.md#generator-changes-required-before-migration-december-12)
    with the user before BS1d. Source (December 12): "what changes are
    needed to the generator to enforce the new attributes". Approved
    December 14 with the refinements in the
    [Phase 1 decisions](../design/art-base-sets.md#phase-1-decisions-december-14);
    each schema key is still approved when it is added.
  - [x] **P1 you** Decide output subsections (transferred from open topic
    AT13, December 12, on Harbor's note): 83 outputs keep their name but
    move into a subsection only because a base sibling appeared, and 26
    move folders. Decided December 14: keep today's rule, applied against
    the full declared sibling set; these moves are explained deltas in
    each set's migration preview.
  - [x] December 11 scratch trial: workflow-first traits across all phases,
    broad themes, local-only signatures and nonblocking component warnings.
    Preserve old tmp evidence; label inferred character traits and logical
    workflow restrictions as proposals. Verify add-source/add-item/add-hero
    propagation without subscription edits; report coverage/dependency
    differences before considering production implementation. Twelve
    scenarios passed; read-only recheck reproduced 46,353 candidates.
    [Measured findings](../design/art-base-sets.md#scratch-trial-and-findings-december-11)
    are not production prompt/workflow parity or migration approval.
  - [x] Before BS1d, prove scene-linked video scope without subscription
    lists; missing references still error. Done in the December 11
    [standardisation prototype](../design/art-base-sets.md#standardisation-prototype-v2-december-11):
    a video keeps its explicit source scene; a scene unavailable to that
    character skips the video with an info diagnostic, and a scene that
    exists nowhere is an error.
  - [x] Before migration, resolve the later-phase order gap. v2 renders
    the retained later cards through the production prompt generator.
    The 436 that differed (December 11) all came from one prototype rule,
    "rotation convergence", which dropped 445 character overlays whose
    changes were only library picks (for example Angelica's own gown,
    jewelry and makeup on a showcase card). The user chose to keep
    character choices; with the overlays kept, all 4,450 retained prompts
    are byte-identical.
  - [ ] The user's re-review of the `fill` rule (shared items that declare
    the values each character fills).
  - [x] Angel classes (transferred from open topic AT11, December 11).
    Each Angel counters the class of the same-element rival (women: the
    Drakn Sisters; men: the Drakn Bound); the Neutral pair are Heralds.
    Recorded in the
    [Angel codex](../codex/heroes/angel_primes_codex.md#classes) and each
    Angel identity's `profile.class` (an optional schema key the user
    approved December 11); `audit codex` checks they agree.
    The class names are a starting proposal and may still be renamed.
    Seraphine (Paladin) now receives paladin holy plate through her class.
  - [ ] **P2 you** Angel "WARDROBE TEST" cards (transferred from open
    topic AT10, December 11): 690 of the 1,299 Angel Primes `4_Wardrobe`
    cards carry "WARDROBE TEST" notes. Commit `dca010c18d` (October 8)
    spread wardrobe pieces across Angel cards to fill audit gaps. With
    classes in place, decide per family whether they become
    trait-selected base wardrobe, stay as kept character choices, or
    retire. The 10 class-armour cards among them are already settled.
  - [x] Before BS1d, prove
    [named sharing](../design/art-base-sets.md#character-owned-sources-and-named-sharing)
    in scratch: declared at `_hero.json`, phase, subfolder and workflow
    levels with nearest-wins and `character: self` narrowing (selected
    December 11); a rival receives later owner additions, `{HERO_DIR}`
    resolves to the owner and recipient-local recipes win. Proven
    December 11, with the borrowed `-as-<owner>` name.
  - [x] Standardisation prototype v2 (December 11): renames,
    retirements, shared celestial and heels, element and class gating, the
    Angel class settlement, the brand subject and Sovereign Test as the
    test workspace, with naming and prompt checks against production. The
    code now lives in the tracked
    [prototype folder](../../prototypes/art-workflow-sources/README.md);
    output stays in ignored scratch. Findings are in the design; follow-ups
    no exit criterion needs are AT12 and AT13 in the
    [open topics](2026-12-10-art-open-topics.md) (AT10 and AT11 moved
    here).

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
- [ ] **P1 either** BS2c Inventory the remaining physical-file consumers:
  scaffolds (`scaffold_angel_library`, `scaffold_alpha_poses` and others
  that scan `_sets/<group>`), audits and `check_kits`. Known scaffold debt:
  `scaffold_hero_core.alpha_chain` creates Barefoot/Heels cards with
  `pose-female-human.txt`, whereas the repo uses
  `footwear-preserve-reference-human.txt`. December 12: retire, do not fix.
  Every scaffold is removed in Phase 1 (design G15, Harbor's step 1f), so
  this debt goes with `scaffold_hero_core.py`. Audits and other consumers
  move to set files and identity keys (G11).
  - December 15: retired generic and Edit scaffolders, including alignment,
    commands, menu and scaffold-only tests. No alignment applied to other
    sets. All 70 custom policies have recipe references. Keep Alpha pose
    scaffolding until pose lists replace it. In the next migration, Beacon
    should move remaining logic permutations to synthetic fixtures, keeping
    representative generator integrations and full output comparison at
    migration time. Fold the 25 male study overrides into shared component
    selection when v3 supports it; preserve both heroes' corrected text.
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
  - ~~Rename the generic heroes from `female` and `male` to Evette and
    Kris.~~ Reversed December 14: the generic heroes keep their names.
  - Apply the December 11 standardisation (see the
    [design](../design/art-base-sets.md#standardisation-prototype-v2-december-11)):
    retire `ponytail-test` (removed from the female base and Sarazin repo
    output December 15; Drakness and installed copies remain) and the Angel
    class-armour wardrobe tests; share
    celestial and heels; rename heels and barefoot placeholders after their
    art; gate the Sister pieces by element or class; move test material to
    Sovereign Test.
- [ ] **P2 either** BS2f Later-phase rollout after each set migrates, one
  family at a time. December 12 split: migrating each family is Phase 1
  (BS1d step 1e), with prompts matching the settled outputs. The
  per-family curation below is Phase 2 content work (BS7) and starts
  only after Phase 1 closes. For each family:
  - curate its base by character type
  - declare intentional workflow/folder `when` conditions without
    introducing per-hero subscription lists
  - keep each character's own choices (gown, jewelry, makeup picks) as
    small character overlays; converge one only when the user curates it
    (December 11). A newly added shared item has no overlay, so every
    character gets its defaults until an override is curated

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
- [ ] **P1 either** BS3c Retire `_kits` with their scaffolds in Phase 1
  step 1f. The user decided on December 12 to delete all 32 kit files,
  after BS1e v3 shows every kit value is in the identity or the converted
  tree, or is listed as stale. Git history keeps them for Phase 2
  harvesting. Migration reads existing cards, not kits, because the kits
  are out of date. Alignment rank is read from the identity
  `profile.alignmentRank`, not from the kit.
- [ ] **P3 you** BS3d Placeholder: normalize hero identity file naming.

### BS4 Refresh-speed prerequisites

- [ ] **P2 either** BS4a Speed up refresh before full catalogs multiply
  sources about 3.9 times. Decided December 14: each workspace installs
  the full eligible static catalogue (no allowlist or cap), so refresh
  speed carries the growth until V2. Baseline: a no-change full refresh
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
- [ ] **P2 either** BS6d Trait validation: every trait a workflow/folder
  condition uses must resolve from the card or identity, with unknown and
  explicitly non-applicable traits distinguished.
- [ ] **P3 either** BS6e Pets and companions: companion pieces from the pet
  and dragon identities, and art links for the 10 pet unit cards.
- [ ] **P3 you** BS6f The 15 Epic and Legendary heroes: art identities and
  card traits (sex, race, class) so they join as photo-likeness heroes.
  At least three are creatures (Leviathan, Granite, Stone Sentinel; Titan
  unclear) and need the text-to-image route instead (self-review O1).
- [ ] **P3 either** BS6g Give the Sovereign Territories brand set a role.
  Selected December 11: the brand is its own subject, independent of
  characters and classes ("It is it's own thing independent of characters,
  classes and other things"). The prototype gives it `_subject.json`, no
  traits and no base set; schema and migration remain.

### BS7 Phase 2: optimize, standardize and reduce (after Phase 1 closes)

Held until every Phase 1 exit criterion in BS1d is met. Prompts change on
purpose here. Each step shows a prompt diff and the affected outputs,
and the user approves content changes per family. Source: Harbor's
two-phase plan in the
[review brief](../collab/2026-12-10-art-base-sets-review/messages/20261211T044420Z-agent-988b0aa1a698-review-brief.md)
and the user's December 12 direction; see the
[design](../design/art-base-sets.md#two-phases-december-12).

- [ ] **P2 you** BS7a Decide which layer owns which default (base set,
  set, folder `_defaults.json`, character, recipe). Also decide where the
  scene table lives, and whether looks live in the identity
  (`art.looks`) or a sibling file. Record the answers in the design.
- [ ] **P2 either** BS7b Make names and tags consistent, including the key
  merges M1 to M5 (Q-503232aea58b-8), before anything references looks.
  Include the sex-tagging pass for female-looking pieces that reach men
  (v3b: 1,844 warnings, 308 heels selections; the warnings stay visible
  until then).
- [ ] **P2 either** BS7c Add named character looks (`default`, `robe`,
  `battle`, `lineup`, `signature`, including a signature pose). Fold the
  `art.default*` identity fields into `default`, keeping them as aliases
  for one release. Absorb each character's `scenePicks` into its looks
  rather than keeping a second copy.
- [ ] **P2 you** BS7d Tooling proposes looks from the Phase 1 candidate
  report; the user approves each before any recipe uses it.
- [ ] **P2 either** BS7e Rewrite recipes to name looks, one family at a
  time, including the per-family curation from BS2f.
- [ ] **P3 either** BS7f Push the remaining repetition up into set and
  folder defaults, including whatever v3 did not absorb.
- [ ] **P3 either** BS7g Give every character signature looks and poses,
  remove the aliases, and remove overlays that only repeat a look.

Phase 2 exit criteria:

- the layer-ownership rules are in the design and the validator enforces
  them;
- names and tags are consistent;
- every character has `default` and `signature` looks;
- repeated picks have fallen to a level the user accepts;
- a new scene can be written with look names only.

### BS8 Workflow V2: runtime choices (holding, after the base-set work)

Held: nothing here is active, and no exit criterion of this plan depends
on it. The name "V2" is a working name. Source: the user's December 14
direction and the side-bar
[comfy-filename-naming prototype](../../prototypes/comfy-filename-naming/README.md);
see the
[design](../design/art-base-sets.md#workflow-v2-groundwork-december-14).
Phase 1 only carries the groundwork constraints (BS1e, BS1d entry).

- [ ] **P3 you** BS8a Design Workflow V2 once the base-set work is done:
  its name; the parallel V2 `ST` templates; the dropdown nodes for the
  common choices (poses first, then garments, backgrounds, lighting and
  size); how the node calls the Phase 1 assembler so each choice sets the
  output subdirectory and filename exactly as its static twin does; the
  "freeze" option that writes a static workflow from a chosen
  combination; and the per-set opt-in.
- [ ] **P3 either** BS8b Generator support: emit static or V2 workflows per
  set from the same art data, export each choice list from data rather
  than retyping it in ComfyUI, and reuse the Phase 1 assembler.
- [ ] **P3 either** BS8c Dynamic naming for the generic workspaces first
  (`sovereign-females`, `sovereign-males`): the person-neutral workflows
  file each output under the loaded person (`{name}`) and source ID. The
  hand-converted `zz_Workflows` pilot copies are frozen and are replaced
  once the generator emits V2.
- [ ] **P3 either** BS8d Later and optional: add only the source ID to
  assigned-character workspaces, once the identity record exists
  ([AT14](2026-12-10-art-open-topics.md)).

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
| `scaffold_hero_core` footwear template | BS2c | Retires with the scaffold (December 12) |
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

## User source (verbatim, December 11)

<!-- markdownlint-disable MD013 -->

Coverage: the governing principle and workflow-first compatibility are in
the canonical design; the completed BS1e scratch trial covers prototype
analysis, inferred traits, broad themes, local-only recipes and advisory
sub-item conflicts. Its remaining video-scope and prompt-order gates are
open above. No production implementation or migration is authorized here.

```text
I have a thought - how about each piece of art defines what type of art it is - clothing, weapon, armor, etc... (we'll have to make a catalog of art types and curate it) as well as what type of race, class, gender, etc... within the art file itself or in the folder it resides or parent folder we then match that up against traits of the character.  Some things can be all for races, classes, etc... it would be like a traditional MMORPG or ARPG game where you collect pieces of armor, clothing, bags, etc... and you have slots those things can fit into hence we can use those as compatibility rules instead of having a specific table for a hero of what to include or exclude for workflows.  Basically the same data-driven concept of ensuring each hero has proper traits and then the workflows bind to that hero at runtime base on those rules - not separate mapping file.    The reason is that I don't like the _hero.json where after you add a new item you have to go to each hero and add the entry to make it show up as a workflow.  The entire point of the previous source-driven workflow was that if I added a new .json files and ran the generator, the file would show up without anything other configs and uses rules for how to name things.  But I didn't realize how many copies of the .json file I would need to put out there to make a new item usable for all hero's and hence this _base_set work ... but the #1 principle needs to be if I add a workflow into andy phase 1_Alpha through 7_Video I can then run generation and it will show up everywhere it's supposed to based on compatibility rules (which these rules will help with the explosion of workflows or enable the explosion if I want that in early 4_Outfits)  The compatibility issue solves for gender, race, class, and really could be any trait or attribute that comes standard on all our characters.  I know this is a lot to think about - but I much prefer this approach as it's also proven in the industry for games like EverQuest
```

```text
Please capture that guidinig princiiple somewhere so we can continue to anchor to it for the entire workflow management system we're building.  We've gotten one aspect sorted out and now this is the next aspect.  So let's see if we can't sketch out a system that works and also doesn't end up being overly complex mapping itself.  The race, class, sex, element and body type might solve nearly most of the situations and the other levels can be looser and maybe it's less about the art-pieces and more the workflow to character traits ... but let's look at all the data we mapped out and develop a SIMPLE yet effective system that can reduce some of the sprawl of workflows, but also allowing me to easily add workflows to characters *by still defining a workflow directly in a character directory that makes it for that character only - which will be signature and other items we do not want to show up anywhere else, classes, etc... Once we figure that out we can see.  So maybe we first just start with character traits as attributes to control the mapping.  What I don't want have happen is that a scene is setup for a necromancer to use a piece of armor and somehow that armor "voids" the scene for the necromancer - I'd prefer more of a warning in that case as the scene for the necromancers should take prioirty and even if somehow the clothing or armor was not right - we'd still generate the workflow, but would either warn or just audit that so we know there maybe be some incompatible sub-items in the workflow, but since the main workflow was set to a human, necromancer that it is use for Drakness anyway.  Make sense to try to do the deep analysis and how we'd update all the tmp output for the new approach?  You can do all the analysis, use some logical mappings of your knowledge to insert classes, etc... and make sure that it makes sense to who can see what - and things like halloween and other themes should be all classes, all races, etc... unless somehow the workflow itself is very unique to a class etc....
```

Coverage: directory ownership and named sharing are recorded in the
canonical design; the declaration-site decision and scratch proof are open
under BS1e above.

```text
I would also assert that if a workflow is in a character directly that implies which character it belongs to specifically and we don't need other meta-data to override (the only exception could be that if we also wanted to add another character to use the same - like maybe their rival sister, we could specify that as another character specfic attribute in the folder or specific workflows).  Say that I wanted the rival angel for Drakness to use the same - we could specify either "character: Rival" or even "character: Angelica, Nyxene" these are illustrative, but give me a way to define some items for a character and then have other cards "mimic" that Rival in special edition of cards without having to move the Drakness files out of Drakness and into _base_set ... if that makes sense.  Over time we'll have more _sets for the Sisters, Angels and I just want to ensure our principle will hold when we do more of these advanced series.  Especillay if I want to put out a new _Rival series of cards for them.
```

```text
I think it could be declared within a _set and at any level within the characters folder structure.  So if defined in the _hero.json (after we revamp it) that would mean everything for that character in the set is available to the rival or other named charracters.  If put in 4_Wardrobe .json file it would  mean all wardrobes, if out in 4_Wardrobe/clothing all clothing or if it's in a specific .json for a workflow - basically I think every level in the hierarchy and we could also have "charcter: self" in specific areas that restricts a specific piece or some concept to allow a broad list shared to another character, but exclude specific items.  I know that complex, but it's also simple as a standard if we can sort that out.
```

## User source (verbatim, December 11: standardisation)

Coverage: the [standardisation prototype](../design/art-base-sets.md#standardisation-prototype-v2-december-11)
records every decision below and its measured result; open items are in
BS1e and the [art open topics](2026-12-10-art-open-topics.md) (AT10 to
AT13). The ask_user form answer is preserved as returned by the tool.
No production implementation or migration is authorized here.

```text
I'm actually a fan of -as-drakness, but we do need to see how the generator parses that and what directories it created for the workflows and if it nests it in /as/drakness or /as-drakness as the output locaiton for images.  Ultimately that understanding will help make a decision
```

```text
That's actually a good gut-check on the entire output when we're close to settled to make sure we understand what both the generated workflow structure is and what the saveimage prefix ends up being.  
```

```text
So, it will be ok during this process if some names do change as we define the standard _base_set items that were copied and pasted and somewhat slightlly altered on a per-character or per-set instance.  This process is addressing that drift to standardize those things and I accept things being renamed as we're basically starting the process over from scratch for generating art - since Harbor is completely rebuilding the library, everything we have done in ComfyUI up to this point is all just prototyping and learning.  So given that, how does that change your view of the findings.
```

```text
Where we see any character specific items that have drifted, we probably need to inspect what they did or are doing and then we can standardize.  There were past experiements happening in different characters and some of those workflows might actually even be able to be retired and we now follow the _base_set instead.  So one last re-check on the findings with that in mind.
```

```text
1.  I agree that we should restore and share them assuming we can incorporate any unique pieces for the character so they aren't always unique - since the celestial armor is common, but some of the details include specific class or character details.  2.  I agree.  3.  I agree this is good for the element trait linkage.  4.  The "female" in sovereign-females should probably be defined as a unique name to make it less confusing and I thought we had thought of a name for that - or maybe it's the names we use in sovereign-test ... because it was a "generic" place to test workflows and stop "testing" so much in a named character like when I used Angelica or Drakness so much.   5.  Yes, we can retire ponytail-test (and any other things that are obviously things testing and we're done with that now)
```

```text
User responded: classFlavoured=class, angelClass=I think some of this was experimentation as well - so we need to think about the intent I had at the time and what truly makes sense for those characers., genericNames=evette-kris, fixD=I think I like the existing rule, based on how the art images are generated - so keeping that until I start to see some of the final results and then may re-decide., primeCustom=I feel like it's local to the test hero's so I have a skeleton of how to handle all the custom policies work in that workspace - otherwise, we keep the sovereign-test as a permanent location and they move to there.  I feel like sovereign-test could become a permanent "testing" workspace and that I even move away from using sovereign-females and sovereign-males as "test" locations., notes=Comments back to your 5 points you raised - 1.  Is there an approach that if I defined a piece in the _base_set we can eliminate the need for creating the _defaults.json since we know this is available to Sisters or Angels (or maybe female Hero's)?  Remember the guiding principle is if I put it in the base set, ideally I don't need to also create another .json file to make it available to a well know character, element, class, etc...   2.  I think that's good - but I need to re-review.   3.  I like that and it should be easy for me to adjust in the _base_set and then automatically it shows up for the proper characters by those attributes.  4. It's great to do the clean-up as I had a lot of old stuff we don't need.  5.  Solid improvements, although I don't know why we have heels-prime, so we can discuss maybe I mis-answered something there.  
```

```text
As we do this - if a workflow isn't named properly or stored in a folder that is too general, we can adjust those as part of this rebuild approach - so some liberty is ok where it makes sense.  Heels is a good place where it was just a "concept" and probably could have been fleshed out more to use proper names of what the art will be.  Heels can mean many things and it was just a "get something in place quickly" name at the time.
```

```text
1.  Yes, make it simple instead of prime.  2.  Yes, we can settle those cards.  3.  It is it's own thing independent of characters, classes and other things.  4.  should we be keeping all this code for the prototyping in another location within the repo instead of tmp?  Maybe a top level for them?  Just needs to be clear it's prototype code and not actually tooling.  It's a highly useful set of code and will be necessary to build for the one-time upgrade of the data/art and data/animation along with updates to the generator to support the new structures and schema we'll require.  I'd like to get things completed to the point where we can do the hand-off for independent review - but it'll happen locally since the output is in tmp and we don't need that in the repo - unless we let Harbor run the script locally and have him evaluate the entire scope of work.
```

## User source (verbatim, December 11: Angel classes and wardrobe choices)

Coverage: BS1e records the Angel classes, the kept character wardrobe
choices and the transferred "WARDROBE TEST" decision; the design's
decision 6 and standardisation table record the rules; open-topic
placement follows the first message's point 3. The two ask_user form
answers from this exchange could not be recovered byte-exact from the
session log; their summary below is Beacon's, not the user's words:
use the proposed classes (male Angels counter their Drakn Bound rivals,
the Neutral pair are Heralds) and add them to the codex; keep each
character's choices where they matter, with small curatable character
files; a newly added item gives everyone defaults until curated; "mixed"
on variety because it exercises more art; steer picks by palette and
traits; the review is "pretty close" to ready.

```text
1) The fact angels are missing a class is something we should fix as part of this as each element was supposed to have a class for them that represents their counter to their rival sister.  2) We should discuss the shared item replacements and what that means as it sounds not right.  3) If an open topic has a dramatic impact on this work it should be in the plan, if it's cursory or truly can be handled later it can be left in open topics - I think that was the guidance, but if I'm wrong that's fine - we just need to review them before we close the work on the plan - which is still design and prototyping only at this point.  4) Are we at a point where we can do the independent review or need to settle on these first?  
```

```text
At one point we did align the Angels to Sisters in some concept, but we had not created the official deck yet as it was  a follow-on deck, but if we need that card or character definition we need to figure that out since I had assumed that even without a full deck defined that the class was also provided somewhere in some documentation.  But that might have all just been in transient docs and possibly removed or exists just in a .md file somewhere.
```

```text
Do the angel classes make it into the codex and official records as well?  Where ever they need so we don't just have them down in the art only ?
```

### December 11: independent reviews and the user's decisions

Coverage: BS1e records both reviews and the user's decisions, and adds the
v3 prototype and BS1d entry-checklist tasks; the design's "Independent
review decisions" table holds the rules; the review brief records each
answer. The user's decision form was accepted with every recommended
default and no notes; the summary is Beacon's, not the user's words (see
the plan's BS1e entry).

````text
Here's one from Harbor - and he might have questions for me - but I have not answered them - "My review answers are pushed as commit `8ab1f0f4a0` on `work/sandbox-rebase-acceptance`. No other reviewer's answers had arrived when I fetched, so the merge had no conflicts. The commit contains only my answers and the thread README's current state; the pre-commit checks, including markdownlint, passed.

**What I reviewed:** revision `3dca0d4cd1`. I rebuilt the prototype into `tmp\prototype-review-503232aea58b`. All 7 handoff commands succeeded in 279 s, quicker than the 6 to 9 minutes in the handoff, and my numbers match it: 21 proofs pass, retained prompts are byte-identical to production, and there are no errors. I wrote my own findings before reading the earlier self-review. My reviewer ID is agent-503232aea58b.

**Main findings**, all measured unless marked:

- **Missing traits are dropped silently.** A character without an element or class quietly loses those workflows; they show up only as a total count. Sovereign Test can't exercise element or class gates for this reason.
- **Typos in `when` values aren't caught.** A misspelt class ("Paladn") reached nobody and produced no error.
- **Male outfits are blocked.** Every outfit folder is limited to females, so a new untagged robe reached 24 females and 0 males. That contradicts the decision that untagged items are for both sexes. Male heroes get 14 to 15 Alpha workflows against 1,361 for a female.
- **Drakn Bound would wear Angel defaults.** The Bound heroes now get about 418 workflows each, which quietly overrides "Bound stays light". The base wardrobe defaults were set by majority from Angel cards, so Hauk-hammerfell (one of the Bound heroes) gets a necklace, earrings and bare feet under plate armour, with no warning.
- **Videos don't follow shared art.** A set video was skipped for a character who had received the scene it uses through sharing. Three base videos also only work when a character happens to have a scene with the same name.
- **Duplicate character names go undetected.** Sharing is keyed on folder names, not identity IDs. A second character named `nyxene` produced 1,824 workflow IDs identical to the Angel Nyxene's, with no error.
- **"Signature heels" is misleading.** Only the 10 Drakn Sisters have their own; every other female silently gets generic stiletto pumps.
- **Scale:** outputs go from 12,839 to 49,140, and one new pose adds about 5,457. Refresh time would grow to roughly 25+ minutes, but that is my inference, not a measurement. Per-workspace selection should come before the migration, not after it.
- **Rotation:** I recommend against a declared rotation, because adding an item would reshuffle existing prompts. Keep the per-character choices as explicit files. Folding repeated choices into character defaults is optional and would remove only about 93 files.
- **Before this becomes tooling,** I list 13 changes in priority order. They include a rename map so deploy can relocate the 186 removed or renamed outputs and 109 moved ones in Production workspaces. I also list what a new character needs beyond the model: an identity, traits, photos, and the groups and workspace entries.
**Simulated new set:** I added two characters, a shared scene, a new pose, a robe and deliberate typos; the results above are what they exposed. One thing I only read in the code rather than ran: a misspelt character-specific piece silently falls back to the shared one.

**Self-review:** I agree with most of it, including one way to say who a recipe is for and splitting off the creature Epic heroes. I disagree with keeping the rotation mechanism. It misses most of the findings above.

I added five questions of my own: three for you (missing traits, male outfits, how much the Bound get) and two for Beacon (videos and sharing, identity keys). The thread README now records the revision, me as reviewer, the open questions, and that nobody has confirmed reading the answers yet. The scratch output and simulation stay local and weren't committed; their file hashes are in the Q8 answer."
````

```text
There is another review as wel - from another agener Beacon
```

```text
It's just two - sorry - didn't realize you saw both
```

```text
IF you want to attempt answers he had for me that's also fine
```

### December 12: goal #1 alignment review

Coverage: the design's "Independent review decisions" table records the
Angel set defaults and the goal #1 acceptance proofs. BS1e's v3 task and
the authoring reference carry the work. The summary of the user's form
choices is Beacon's, not the user's words: record the proofs and the Angel
defaults first, then build v3; make Angel wings and drift set defaults.

```text
So where are we at and let's review everything to make sure that what we all decided does align to our #1 goal with how we can define new workflows in the _baset_set and not require all the additional files to be created for characters unless they want to extend/change or adapt an item in the base set.  Following the basic pattern of adding new charcters, new art and new things without scaffolding or having to create all the character art until we know we need to create their own unique pieces and workflows.
```

### December 12: Harbor follow-up (Q-503232aea58b-6 and -7)

Coverage: the design's "Independent review decisions" table records the
missing-own-piece, required-traits, honest-names and housekeeping rows;
the new "Generator changes required before migration" section answers the
generator question; BS1e carries the v3 work, the G1 to G15 review and
the AT13 decision. The form choices below are Beacon's summary, not the
user's words: Q6 Harbor's proposal (fallback with a note, orphan warnings,
element-keyed Angel fallbacks, proof 2 on `angel-primes`); Q7 Harbor's
proposal with Sarazin and Nizaras given an element and a class; heels
split into an honest generic name; accept the other three notes.

```text
Harbor has responded to the first updates - but we also need to discuss your questions
```

```text
The questions are local now ... from HArbor
```

```text
I pullled them down
```

```text
Just want to make sure we're still focused on the design and the plan for how we'll move ahead and one additional thing is what changes are needed to the generator to enforce the new attributes in the .json files as e are focusedon the data/art but the work also need to incorporate the coding changes in generator before we ever move to implemenntation
```

## User source (verbatim, December 12: two phases)

Coverage: two phases and Phase 1 exit (Outcome, BS1d, BS7); scaffolding
retirement (design direction 6, G15, BS2c, BS3c); step 1b table-driven
scenes and alignment rank (G16, BS1e v3); `scaffold_edit` custom policies
(BS1e v3 retirement checks; they are family-level shared pieces that
stay); identity `default*` fields kept exactly (G17); looks in Phase 2
(BS7). The `_kits` deletion and the approval of the amendments were
chosen in a form. "Delete `_kits` in step 1f" and "approve the
amendments" are Beacon's summaries of those choices, not the user's
words. The freeform answers are quoted below.

```text
Beacon, fetch and merge work/sandbox-rebase-acceptance (Harbor's latest is
3dfbc2e6ff), then read the review thread docs/collab/2026-12-10-art-base-sets-review/.
In the review brief, read Harbor's sections from "Harbor: scoping note against the
base-set goals" to the end, in order, and answer Q-503232aea58b-9, -10 and -11
directly below each question.

Context from my discussion with Harbor:

1. Purpose of this work. _base_sets exist to remove the duplication and drift in
   today's data/art. Dropping a new .json into a base set must reach the right
   characters, classes and elements automatically, and set-specific workflows must
   still be possible. The prototype is a one-time converter, so judge the
   converted JSON and future authoring, not the converter code. JSON format and
   tag simplification is not part of the conversion.

2. We are doing this in two phases, in this order:
   - Phase 1: convert to _base_sets, get generation, deploy and publish working,
     fix bugs, and retire ALL scaffolding (scaffold_*.py, bin\scaffold-*.cmd, the
     help and menu entries, the scaffold tests, check_kits). Phase 1 changes the
     mechanism, not the content: prompts must match the settled outputs. Anything
     that improves content goes on a Phase 2 list, not into Phase 1.
   - Phase 2: decide which layer owns which default (base set, set, folder
     _defaults.json, character, recipe), make names and tags consistent, then add
     named character looks (default, robe, battle, lineup, signature, including a
     signature pose). The existing art.default* identity fields fold into the
     default look. Tooling proposes looks; I approve them before any recipe uses
     them. Every step is previewed by prompt diff and the list of affected
     outputs.

3. Changes I want reflected in the plan and design:
   - Retiring all scaffolding is a Phase 1 exit criterion. Amend design
     direction 6 ("Kits and scaffolds wait"), G15 ("retire as their sets
     migrate"), BS2c and BS3c accordingly.
   - Add Harbor's step 1b to BS1e v3: the 85 character scene files generated from
     scene-recipes.json (domain, duty, quiet, craft) must become base-set
     recipes that look those values up at generation, keyed by element, class
     and alignment rank. Otherwise a new character silently gets none of these
     scenes. Decide how alignment rank is handled, since G1 does not list it.
   - Check whether scaffold_edit.py writes per-character custom policy files
     that need a home before it retires.
   - Character art data (looks, signature items) is Phase 2. In Phase 1, the six
     identity default* fields must keep exactly today's behavior in gen_prompt.py.

Please propose the plan and design amendments for my approval before editing
them; I'll decide the _kits question (Harbor recommends deleting the 32 files
in Phase 1). Keep v3 focused on Phase 1. When you reply in the thread, update
its README current-state table and record the revision you read.
```

```text
I think the other 545 could be during conversion, but we need to make sure it doesn't blow up scope - so we just need to be careful about how we do the work.
```

```text
It's great we did the independent review with Harbor and the other Beacon instance ... good to step back and make sure we are on the right track.
```

## User source (verbatim, December 12: readiness for v3)

Coverage: point 1 becomes the explained-parity report (design, "Two
phases"; BS1e v3). Point 2 becomes the rule that hero pieces stay in
`data/art/heroes` (design) and the v3 hero-piece and identity gap checks.
Point 3 moves the per-piece review after v3, under the variety-first rule
(design decisions table; BS1e).

```text
1. We don't need to flag all intentional changes that we expect, I don't expect all prompts to match, but we need to make sure what we're doing is accurate and we understand the expected changes to the output.  2.  We need to address the gaps, but also the identitiy files are supposed to be re-usable pieces within data/art/heros and not _sets the set if only for _set specific pieces.  So want to make sure we don't have an issue that we overlooked in the prototype.  3.  Let's figure this out after we move along, I need to make sure that we have enough varierty in the element based items as we go along and we aren't overly restrictive on who can wear what unless it's truly an element, character or _set specific unique piece.
```

## User source (verbatim, December 12: v3 go-ahead and v3a decisions)

Coverage: the celestial reduction and the v3a build (BS1e v3). The v3a
decisions were form choices. The design's "v3a follow-ups" row is Beacon's
summary, not the user's words: male footwear = combat boots; the 73
untagged items are tagged female in v3b; the test traits are accepted;
the wing and drift fallbacks stand as proposals; the `sovereign-*` sets
are workspaces; the Bound folders are renamed to slugs and reused names
stay a warning; the base videos retire.

```text
We can address the celestial issue and reduce dupdlication there in v3 and I think we're ready for what makes sense to do now
```

## User source (verbatim, December 12: v3b decisions)

Coverage: form choices recorded in the design table ("v3b follow-ups") and
built as BS1e v3c. The answers chosen were: shared fallbacks for new
Angels; the 24 untagged items stay neutral; celebration, realm and haunt
become table recipes in Phase 1; wider Angel wings in Phase 1 only where
prompts stay identical; female-looking pieces reaching men go to the
Phase 2 tagging pass (BS7b); `scenePicks` approved. The only free text,
on `scenePicks`, is quoted below; it becomes the single-home rule (design)
and the BS7c absorption.

```text
Yes. assuming that doesn't create yet another dual-maintenance scenarios
```

## User source (verbatim, December 14: Workflow V2 direction)

Coverage: the two-output direction and the Phase 1 groundwork (design,
"Workflow V2 groundwork"; Outcome; BS1e checklist item), BS8 and the open
topics AT14 to AT16. The form choices were: keep the generic `female` and
`male` heroes (reversing Evette and Kris); record V2 as BS8 with the
groundwork in the BS1d entry checklist. The subsection and notes answers
are quoted below.

```text
Let's revisit the decisions based on what the prototype is suggesting - like leaving sovereign-females/female "as-is" or changing to a more generic name (or just accept female) and assume we'll support the custom workflow will address the name of "female" (or whatever we choose).  Let's make sure the work we are doing with poses and other things that cause "sprawl" will align to the concepts of the future custom-nodes with drop-downs for the "common things" we'd want to change and how those might also change the directory of the output (similar to how we do that today) so that choosing a new pose will output the file into a subdirectory and change the name of the output file.  This is just foundational work and we now know we'll consume the art .json files in the generator who can generate all the static versions like we will with the base_set work as well as the V2 versions (or whatever we will name them) that allow for those drop-downs at "runtime" rather than pre-generated.  What else do we need to incorporate back into our plans so it's more clear that we know there's a V2 of the workflow processing to come.  The design details of that will happen after the base_set work is done - but we're laying foundational work to support it since we now know it's possible.
```

```text
I think the sibling rule can stay for now since the logic for the subsection portion of the image prefix does nest the output in sub-directories today and in the future, we won't generate those pose variants statically and every V2 prompt will support poses (and whatever else we add) more dynamically.  Unless you feel strongly about this decision.
```

```text
I agree that what we'll be doing is folding in the prototype learnings into a future phase of the work on art and workflows - we'll figure out that name, but that's where the off topic items can be the placeholders to make that align so we keep focus on deliverying phase 1, but make sure whatever we deliver in phase 1 support the future phases or is an easy adaptation to what we are doing.
```
