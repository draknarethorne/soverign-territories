# 2026-10-22: manual prompt migration into reusable art data

> **Superseded:** 2026-12-03 14:20:00 -06:00 (local offset recorded).
> **Reason:** the manual prompt migration is complete; the user consolidated
> all workflow, template, generation and deployment work into one plan.
> **Successors:** [source-driven art pipeline plan](2026-12-03-source-driven-art-pipeline.md).
> **Unfinished work:** every open task now has a plain-text record; transferred
> work lives only in the successor's
> [transfer ledger](2026-12-03-source-driven-art-pipeline.md#transfer-ledger-2026-12-03).
> **Context:** Edit series decisions moved to the
> [art-data reference](../../../../data/art/README.md#edit-series-decisions-dec-1);
> the [consolidation audit](../../../audits/2026-12-03-workflow-plan-consolidation.md)
> records each disposition.
> **Completion:** the migration scope is delivered; archival is not visual
> acceptance, which moved to the successor.

**Status:** done (manual migration delivered; remaining tasks transferred or
closed by user decision on 2026-12-03)

## Result

Delivered: the `0_Edit` stage and its six Edit families, the prompt-ordering
standard, retirement of `1b_Experiments`, the generic Female set relocation
and the Dec 1 Edit alignment, regenerated and deployed to four workspaces.
Closed without implementation by user decision: the remaining manual-draft
fidelity tasks (P1-P3, P13-P16) and `prompts/_edit` archival (P22, formerly P10). Dropped:
the PAR render reviews and P6/P20. Transferred: P9 to WFP5, P19 to WFP2/WFP6,
P11/P12 to WFP8. The sections below are history.

## Dec 2 source-driven generation and workspace placement plan

**Status:** moved 2026-12-03 to the successor plan, which now owns this
direction, WFP0-WFP8 and the preserved Dec 2 feedback.

**Goal:** valid new, moved and renamed art and animation assemblies flow
dynamically through generation into workspace folders based on their actual
source locations, with the same processing and output-prefix rules. Phase 0
organizes animation sources into the intended phase/family structure.
Workspaces select a source set or character subtree and use the same relative
layout across homes, without per-workflow routing setup. Remove obsolete
workspace/workflow placement logic and its configuration as part of phased
implementation, and provide progress, diagnostics and measured phase timings.
Keep generated repository artifacts flat/stable where practical, and remove
or consolidate obsolete steps and mappings when their other consumers are
proven safe. Renames may lose Git history if reliable detection is unavailable.
The [proposed internal design](../../../design/art-workflow-generation.md) owns
the detailed target, exceptions, failure cases and acceptance examples; the
[Angel Primes audit](../../../audits/2026-12-02-deployed-workflow-structure.md)
records observations and the user's current preference.

The supporting plan includes ordered work, dependencies, exact
review/implementation/publication gates and acceptance criteria. Related raw
user direction and the original feedback note are preserved
verbatim at the end of this plan. The ignored feedback source remains in
place for review and has not been filed.

## Dec 1 Edit series consistency review

**Status:** the approved Edit alignment has been generated and deployed to the
four requested workspaces. This section refines existing WFE2, WF1, P11,
P14-P16, P19 and P6. Candidate disposition and visual acceptance remain
separate gates.

### Requested series and current evidence

| Family | Requested purpose | Bounded current observations |
| --- | --- | --- |
| Background | Clean the backdrop and unwanted elements; plain, bust, basic, enhance, plus and custom choices. | Sampled Basic cards select a reusable, non-character-specific bust piece; generic Basic also selects a body piece, while Angelica and Drakness select their Prime frame. Compare these with the agreed Basic intent below; component selection alone does not establish the intended character bust or rendered result. |
| Cleanup | Extend the existing background and remove unwanted elements; the same ladder, with a plain no-enhancement option. | Generic Cleanup Basic includes bust, body and a skin adjustment; there is no plain `female-edit-cleanup` assembly. |
| Enhance | Extend existing scenery and adapt clothing to reveal more of the figure, preserving source characteristics in the plain variant and using character-attribute levels in suffixed variants. | Generic Enhance has Basic/Bust/Plus/Custom but no plain Enhance assembly. Bust still selects hair, eye and skin key details, and its task clears props. |
| Full | Expand the incoming image to head-to-toe without character enhancements; bust, basic, enhance, plus and custom are separate choices. | Generic Full selects a full-length extension and source hair, eye and skin preservation, but also selects generic bust/body changes and a camera-facing gaze. Full Basic and Full Enhance are absent. The selected extension text alone does not establish that a render will continue the pose or background correctly. |
| Deluxe | Full enhancements with varied bedroom poses, setting-sensitive outfits and source-fabric/background influences. | All 265 active Deluxe cards explicitly select likeness and a bedroom background, but none selects `wearing` or `result_outfit`; the sampled baseline uses a neutral bedroom and face/eye/skin preservation. Outfit, setting and intentional identity changes need a reviewed proposal. |
| Pose | Basic pose options using the existing background and full character enhancements. | The sampled grounded pose selects a studio background and body-preservation policy, not source scenery and full enhancement. |

Across 711 active Edit assemblies inspected, all explicitly select a
`likeness` component. That proves selection, not rendered fidelity. Existing
Deluxe face preservation also fixes eye color and skin tone, which may
conflict with deliberate character enhancements; distinguish facial identity
from explicitly chosen appearance changes.

Each series should provide a dedicated `-custom` with independently selected
`background`, `edit_task`, `result` and `wearing` controls. The ordered shell
exposes those anchors. The generator supports custom-policy `append` and
`replace` modes, but individual examples do not yet establish a consistent,
conflict-free set of four controls for every series. Series-specific pieces
can extend shared policies where appropriate.

### Q&A decisions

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
- **Non-explicit outfit adaptation:** the user approved updating the previous
  exclusion of clothing removal from real-person photo workflows for
  non-explicit outfit adaptations. The requested changes include fitting
  clothing, removing an outer jacket, and adapting existing fabric into the
  Plus outfit. New framework data should not add explicit anatomical
  descriptions; existing user-curated identity fields flow through as clarified
  above. This does not claim existing prompts or installed workflows have changed.
- **Positive outfit wording:** describe the desired final garment and how it
  derives from the incoming outfit's visible fabric and color, rather than
  emphasizing removal. For example, specify the intended two-piece style and
  source fabric so the model need not choose an unrelated color. The existing
  same-fabric two-piece piece is the starting point; extend this approach to
  other selected clothing options, including the approved Deluxe directions.
  Apply the previously agreed fallback when no fabric is visible.

### Deluxe starting direction — approved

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

### Proposed sequence and decision gates

1. **WFE2/P14-P16 — agree the ladder:** define precisely which attributes
   distinguish plain, bust, basic, full enhancement and plus; apply the agreed
   Full versus Full Enhance distinction, and decide how gender-specific figure
   choices and source-relative generic identities behave. Existing names,
   selected inputs and outputs need a consumer map before any migration.
2. **WFE2 — detail Deluxe:** develop the approved starting direction into
   reusable outfit, edit/result and source-informed setting selections for
   every existing pose. Review missing source details and exceptional inputs.
3. **WFE2/WF1/P11 — implement agreed family batches:** reconcile the
   source cards, shared components, template anchors and scaffolders. Preserve
   unrelated recipes, manual sources and deliberately selected inputs; test
   selectable controls, likeness, ordering and nonconflicting appearance
   policies with distinct identity fixtures.
4. **WF1/P19/P20 — after Q&A and implementation:** preview prompt/workflow
   regeneration and publication to the previously requested workspace suite;
   verify selected inputs and backups. Separately audit pre-existing,
   install-only and manual workflows; a name missing from generated sources
   is not proof it is disposable. Report candidates, preserve curated/shot
   and manually edited work, and do not retire anything without an approved
   disposition and recovery plan.
5. **P6 — human acceptance:** compare representative renders for face,
   source-aware scenery, outfit and intended enhancement; generated text and
   passing tests are not visual proof.

### Implementation in progress

- Final validation passed 307 combined prompt, Deluxe and workflow tests,
  `bin\check.cmd`, the 19/19 isolated validator smoke checks and both Edit
  scaffold coverage/alignment checks. The final regression changes compare
  optional template behavior without assuming unrelated Custom key-block
  layout; broader live-data fixture work remains deferred.
- An in-memory preflight resolved 8,469 selected art prompts and 947 video
  prompts without errors or unresolved tokens. Their three source groups were
  regenerated, followed by Qwen, FireRed and MiniMax repository graphs;
  FireRed Alpha was explicitly included. The make previews found no selected
  output-name collisions.
- Before deployment, 9,972 indexed workspace files were copied to ignored
  `tmp\workflow-deployment-20261201-152743-821466` with a SHA-256 manifest;
  the copies and live files matched immediately before deployment. Patch-mode
  deployment added 2,818 and updated 2,098 workspace graphs, with separate
  verified workspace-local backup receipts for every update. All original
  LoadImage selections matched the snapshot; snapshotted `zz_` files were
  unchanged. Repeat deployment previews showed all selected graphs aligned.
- A read-only installed-workflow audit found two unindexed Angelica Bare
  graphs and two unindexed Drakness video graphs in each of her two homes.
  The 12 ST stage templates in each workspace and other manual/capture files
  were classified separately, not as deletion candidates. The detailed
  inventory is in the temporary backup's `workspace-audit.json`; nothing was
  retired. Visual review, actual renders and any disposition remain open.
- The Edit scaffolder added 655 missing assemblies and 24 empty family/target
  Custom placeholders for the 33 defined identities. Its repeat check reports
  none missing. It uses existing identity references, not copied character
  descriptions; Generic Female remains source-relative.
- A separate alignment preview selected 813 existing standard or scaffolded
  assemblies; after apply, the alignment check reports none pending. The
  batch preserves identity references, outputs, hand-authored generic Custom
  examples and legacy alternatives. Standard Pose and Deluxe now select
  source-informed pieces; Deluxe uses eight view-specific wardrobe directions.
  A subsequent preview aligned 296 Deluxe assemblies to eight reusable
  view-specific task, result and wardrobe selections; all proposed prompts
  resolved in memory and retained their existing view and output paths.
  Proposed prompts for all 813 were generated in memory without unresolved
  tokens. `bin\check.cmd` passed after alignment. This does not establish
  model behavior or workspace installation.
- The initial combined generator, Deluxe and workflow run had 53 failures and
  17 errors across 300 tests. Many assertions reflect superseded Edit choices
  or editable JSON prose, and must be revised to test observable structure,
  selected policies and identity flow instead. The five Deluxe tests now pass
  with selected-token and identity-derived checks; targeted identity-marker,
  scaffold preview/apply and legacy-template fixture tests also pass. The
  combined generator, Deluxe and workflow run subsequently passed 302 tests.
  `bin\validate.cmd --isolated --quick` passed 19/19 mutation checks.
- For the current pass, revised tests use controlled identity markers and
  selected-token/section assertions rather than fixing live identity prose.
  Other pre-existing prompt tests still assert editable component wording;
  broader test-fixture redesign and removal of those assumptions are deferred.
- Eleven male Background Frame assemblies were separately previewed and
  corrected to use the outfit-preservation piece without changing their frame
  selections. A further 36 legacy `-pose` alternatives were aligned to the
  selected identity while retaining their pose, camera and expression; Enhance
  Pose also uses the source-fabric adaptation. Their proposed prompts resolved
  in memory. The six hand-authored generic Custom examples were reviewed and
  their defaults aligned without editing their selected custom policy files:
  explicit notebook, clothing, styling, lighting and body examples remain.
  Background, Enhance, Deluxe and Pose use identity-based details where not
  explicitly overridden; plain Cleanup and Full retain source physique.
  Broader semantics of the retained Frame alternatives remain a visual gate.
- Custom replacement can have a cross-slot conflict: some selected
  Enhance, Full and Cleanup tasks still directly request source scenery even
  if a Custom background replaces the background slot. Cleanup and Background
  also select separate prop instructions, so the user chose explicit
  replacement of the relevant controls together rather than automatic
  cross-slot changes. The Pose task refers to the selected background.
  The 128 scaffolded named Background, Cleanup, Enhance and Full Custom
  cards now use a source-pose view that permits the selected hand position.
  A focused fixture checks simultaneous task/result replacement without
  changing background or wearing. The generic examples retain their explicit
  overrides; a fixture confirms all four selected policies emit. User-edited
  combinations still need review because token replacement alone does not
  prove semantic independence.
- Standard Full now selects source-body preservation rather than a character
  frame or generic bust in the generic and 32 named cards; forced gaze and
  eye-detail changes were removed. It uses source-preserving pose and camera
  selections, a new full-view extension that accounts for headshots, and a
  result that does not require prop or jewelry removal. Existing scenery and
  outfit-continuation selections remain. This is a prompt-level change, not
  visual evidence that the model will extend a headshot correctly.
- A new string-bikini Plus piece uses a reusable source-fabric instruction;
  46 existing female Plus cards select it while the old two-piece piece is
  preserved. The 22 existing male Plus cards select fitted trunks using the
  same fabric instruction; no new family variants were created. More outfit
  choices and the remaining agreed family changes remain open. The
  prompt-generator suite passed 165 tests and `cmd /c bin\check.cmd` passed
  after these changes.
- All six generic Female Custom assemblies now select separate background,
  edit-task, result and wearing policies. Eleven new, non-character-specific
  examples fill previously missing selections without modifying existing
  custom policy files. A focused generation test verifies all four policies
  appear for each family; named-character Custom assemblies remain open.
- Added a generic unsuffixed Cleanup assembly that keeps source appearance,
  physique, clothing and pose while using the existing cleanup task. Character
  coverage and the rest of the family ladder remain open.
- `keyDetails` now accepts the existing identity's `ownBust` and `chest`
  fields without requiring a full figure. Background Basic was aligned for
  generic Female, Angelica, Angelo and Drakness as representative pilots;
  the later batch above extends that selection to the remaining standard
  variants.
- A selected clothing-policy file says it preserves clothing but its current
  description requests the opposite. It remains unchanged; the representative
  Basic pilots and the generic plain Background and Cleanup assemblies now
  select the existing outfit-preservation piece instead. The later alignment
  also corrected the 11 male Frame users; continue checking for conflicting
  selections before regeneration or publication.
- The updated prompt-generator suite passed 170 tests. The isolated validator
  smoke test passed 19/19 and `cmd /c bin\check.cmd` passed during this pilot;
  these checks are not a completed Edit-series or workspace acceptance.
- After these additions, the prompt-generator suite passed 167 tests and
  `cmd /c bin\check.cmd` passed. The source-fabric instruction extends the
  existing reusable fabric reference without modifying it.
- Generated prompts and installed workspaces have not been refreshed for this
  change. Input preservation, source pose consistency, facial likeness and
  rendered appearance still require verification.

**Open work:** reconcile the excluded Custom and legacy alternatives; replace
superseded, data-prose-coupled regression assertions without dropping feature
coverage; validate the full batch and schema changes; then preview generation
and deployment and audit workspace orphan candidates before any approved
disposition. The raw feedback remains in the working feedback folder while
this review and Q&A are open.

## Nov 30 Alpha structure and pose audit and plan

### Alpha folder organization follow-up

The subsequent organization request is implemented in repository sources:
128 ordered Prime assemblies, 5 Bare preserve assemblies, 186 footwear
assemblies and 430 celestial outfit assemblies now use their requested
subfolders. Celestial subfamilies are `core`, `plate` (including fitted),
`suit` and `covered`. Angelica's `preserve-prime` assembly IDs and filenames
are shortened to `preserve`; its matching prompt and generated workflow stems
now include `Bare_Preserve`. Existing chosen image filenames are untouched.

The relocation preserved 165 generated prompt files byte-for-byte and updated
165 Qwen and 129 local FireRed generated graph prefixes without changing their
selected input nodes. `poseSource` references, the central bidirectional
layout and the celestial clone scaffolder follow the new paths. Captured
shots, selected renders and installed workspace copies were not moved. Review
old workspace copies and references during a separately authorized
regeneration/deployment; do not assume a rename removes the old install.

Three generic Female test outfits reuse existing silk robe, yoga and western
pieces, with an A-pose baseline and `3qr`, `3qg` and `crouch` variants.
They use a reusable outfit-replacement edit and existing studio, face and
hair components. These are bounded test choices, not a rollout to every cast
member or a visually approved design. WFA1 owns review and integration;
P11 owns input selection and P6 owns real-image acceptance. The silk-kiss
gesture exception and broader naming/duplicate retirement remain open.

Verification: the generator, Deluxe and workflow unit suites passed 288
tests; `bin\check.cmd` passed; `bin\scaffold-alpha-poses.cmd --check`
reported 1,020 planned and none missing. An isolated relocation fixture
checked preservation and collision refusal. All Alpha card paths and outputs
matched routing with unique IDs and outputs, all 1,020 `poseSource` links
resolved, and the 294 existing organized Qwen/FireRed graphs matched their
indexed SaveImage destinations. This is repository/fixture evidence, not
installed workspace, render or visual acceptance evidence.

**Status:** audit and authorized repository implementation complete; not
visually accepted or deployed. WFA1 owns Alpha integration; P14/P15/P16
own source fidelity, slot mapping and tested implementation, P11 input
selection, P6 visual review and P8 any later experiment retirement. This
section refines those existing owners; it is not another active queue or
permission to generate, deploy, render or retire files. The execution spine
continues to select work and its gates. The user's messages are preserved
verbatim at the end of this plan.

### Implementation evidence and remaining gates

The initial pair counts and suffixes in this historical section are
superseded by the expanded batch recorded below. Its former
matching-pose-input assumption is also superseded by the explicit pose
selection correction below.

- Added 303 additive pose assemblies: 155 Angel Primes, 112 Drakn Sisters,
  34 Sovereign Females and 2 Sovereign Males. Of these, 290 are
  three-quarter and 13 are A-pose; 121 preserve a selected posed input and
  182 construct a pose. Existing assemblies are retained.
- The supported `bin\scaffold-alpha-poses.cmd` previews, adds without
  overwriting, and checks planned variants. Both repeated checks found zero
  missing. Its check excludes the explicitly reported Female silk-kiss
  gesture recipe, whose gesture conflicts with a standard A-pose; choose a
  compatible treatment before claiming universal pairing. Bound and dragon
  phase-root poses remain outside this batch. The preview lists source,
  assembly, prompt destination, pose and expected input role; exact workspace
  workflow destinations still require the separate workflow/deploy preview.
- Legacy Alpha pose and photo-first base shells now expose selected studio
  components and likeness. Ordered and legacy shells fall back to identity
  hairstyle or source hairstyle preservation when unspecified; explicit
  hair policies retain priority. Existing source-preserving policies are not
  silently changed to identity styles.
- A preserving edit needs a matching posed source selected by the operator.
  Configured role and filename are not pose verification. Qwen/FireRed prompt
  behavior is fixture-tested; an in-memory check of all 303 actual assemblies
  verified both engine transforms, pose cues and configured input roles.
  Likeness, pose, footwear, hair, and user input selection remain P6/P11
  visual and operational gates. No workspace deployment or rendering is
  implied by repository assemblies.
- Validation: `python -m unittest tools.generators.test_gen_prompt_extends
  tools.workflows.test_comfy_workflows` passed 268 tests, and `bin\check.cmd`
  passed its repository checks and data validation.

### Dec 1 concise names and face-anchor review

- The 303 unpublished variants now use `-pose-a`/`-pose-3q` assembly
  suffixes and `_PoseA`/`_Pose3Q` prompt stems. Their JSON begins with the ID
  and explanatory `notes`. The original phase/recipe prefixes and routing
  remain intact. Preflight found no collisions or generated outputs; all
  303 proposed prompts matched the earlier names byte-for-byte before the
  rename. Existing tracked Alpha names and output paths were not moved.
- The longest established Alpha name found was the Female two-piece
  source-fabric-and-colors assembly (59 filename characters). P9/P19 retain
  any later shortening of established names: inventory assembly references,
  generated prompts, exact workflow/input overrides, installed homes,
  selected inputs and frozen evidence before mapping and migrating them.
- Shared facial identity is already a reusable piece for Edit and Alpha,
  and is now selectable in the existing pose shell. The latter emits its
  positive instruction but not its negatives. The FireRed Prime prefix is a
  separate additional anchor including skin and full-body framing; it is not
  suitable as a universal policy unchanged. P6 owns matched Qwen/FireRed
  visual comparison; P7/P15 own any later consolidation of repeated face
  instructions, anchors and negative handling without conflating skin,
  framing or identity. No engine-wide wording or installed graph was changed.

### Dec 1 relaxed pose and bounded duplicate review

The pair-only scaffolder limitation below is historical; the expanded
batch now includes both three-quarter choices and crouch.

- Added one Female Prime relaxed-A comparison and a reusable
  [`standing-a-pose-relaxed` view](../../../../data/art/studio/views/body/standing-a-pose-relaxed.json).
  It keeps A-pose arms and adds a small weight shift, forward foot and
  optional relaxed knee. The strict baseline and shared legacy defaults are
  unchanged. P6 owns same-source visual comparison before broad adoption.
- A compatible
  [`crouched-forward-camera` view](../../../../data/art/studio/views/body/crouched-forward-camera.json)
  already exists and is selected by the Female silk-crouch assembly. A new
  construction recipe can select that view; an input-preserving Bare or
  footwear recipe instead needs an already crouched source. The existing
  pair scaffolder does not yet create arbitrary-view batches. P11/P16 own
  later generic pose-batch and input-selection work; no blanket crouch
  rollout is implied.
- Read-only inventory of 48 active prompt templates found no byte-identical
  pair. Among Alpha shells, female/male Bare were 90.9% text-similar and
  bare/neutral first-shot bases 87.8% similar; their body, pronoun, result
  and input differences still require preservation. Twelve master workflow
  JSON files had no exact match after removing only the root ID. This is not
  graph-equivalence, installed-workspace or historical-artifact proof.
- Rendering the 303 new pair assemblies in memory identified five
  byte-identical prompt pairs: Female covered-celestial and hair-touch
  A/three-quarter pairs; grounded and relaxed outfit A-pose pairs; and silk
  and silk-crouch A/three-quarter pairs. Their source recipes remain
  distinct, and replacing their original view removes that distinction in
  these counterparts. P8 owns checking graph inputs, seeds, future source
  edits and visual intent before consolidation or retirement. In particular,
  names containing `crouch`, `grounded` or `hair-touch` identify the source
  recipe, not necessarily the selected new pose. No variant was removed.

### Dec 1 expanded pose batch and name review

The counts and source-pose interpretation in this historical checkpoint
are superseded by the explicit pose selection correction below.

- The supported scaffolder now plans 890 counterparts: 292 relaxed
  three-quarter, 293 grounded three-quarter, 292 crouch and 13 A-pose. It
  created 889 new assemblies and reuses the existing equivalent silk crouch;
  the separate Female relaxed-A pilot is the 890th new assembly. The four
  groups contribute 465 Angel Primes, 336 Drakn Sisters, 83 Sovereign
  Females and 6 Sovereign Males planned counterparts. Existing source
  recipes remain in place. The gesture-bearing silk-kiss exception remains
  excluded; the check reports it explicitly.
- New IDs and filenames end in `-a`, `-3qr`, `-3qg` or `-crouch`;
  prompt stems use `_A`, `_3QR`, `_3QG` or `_Crouch`. The relaxed-A pilot
  uses `-ar`/`_AR`. `poseSource` identifies scaffold provenance even if a
  user edits the note, and avoids mistaking an established source ending in
  `-crouch` for a generated variant. The earlier 303 unpublished variants
  were checked for edits, tracked ownership, collisions and prompt outputs
  before migration. New variants omit `audition`.
- The existing relaxed three-quarter and crouch components are reused. The
  grounded studio view retains the forward foot and soft knee while allowing
  the selected footwear's natural heel position; it is not the stricter
  both-soles-flat variant. A new flexible barefoot piece avoids contradicting
  the crouch's raised heel. The first-shot base templates no longer force
  standing independently of the selected view.
- All 889 planned new prompts were rendered in memory and checked for their
  selected pose cues and raised-heel/flat-feet and standing/crouch conflicts;
  no prompt files were written. `scaffold-alpha-poses.cmd --check` reports
  zero missing. Pose-preserving variants still need a matching input selected
  by the operator. Configured Prime-input footwear overrides cover both
  engines for each new pose.
- The name audit found 37 tracked Alpha assemblies containing `audition`,
  including 32 named-character ordered Primes and five Female recipes.
  Their generated prompt paths and existing consumers already use those
  names. P9/P19 retain a coordinated collision, reference, workflow/input
  and installed-home migration rather than silently orphaning them. New
  variants remove `audition`; existing names were not moved. P8 retains the
  prior duplicate candidates for source-intent and visual review.

### Dec 1 explicit pose selection correction

- The user clarified that a named pose variant should drive that pose, even
  when its input is a raw photo or an image from an earlier step. The five
  formerly pose-preserving Alpha edit shells now accept `view` plus reusable
  studio selections. With a view, they request the selected pose, allow pose
  changes and retain their identity and sub-phase edits. Without a view they
  preserve the original pose; all 121 existing no-view prompt bodies were
  verified byte-identical to their pre-change baselines.
- The 363 unpublished variants formerly using a literal `source_pose`
  reminder were preflighted for edits and migrated to reusable views and
  studio components. The scaffolder also added 121 A-pose edit variants.
  The resulting plan is 1,011 counterparts: 134 A, 292 relaxed
  three-quarter, 293 grounded three-quarter and 292 crouch. One equivalent
  existing silk crouch is reused, leaving 1,010 new counterparts plus the
  separate relaxed-A pilot. Group counts are 532 Angel Primes, 386 Drakn
  Sisters, 86 Sovereign Females and 7 Sovereign Males.
- New pose edits request full-body framing from partial source images; their
  studio pieces replace the default instruction to preserve the incoming
  setting. Existing no-view recipes and explicit source choice remain
  available. The input role still supplies only a default; it does not select
  a pose or guarantee a successful change. P6/P11 retain actual image,
  denoise, likeness, hairstyle, pose and workspace validation.
- All 1,011 planned prompts were generated in memory and checked for the
  selected pose, incompatible pose-preservation language and crouch/footwear
  conflicts. Qwen and FireRed input routing and first-shot selection were
  checked for every recipe; each engine used 392 photo, 487 Prime and 132
  Bare roles. These are configuration checks, not rendered results.
- The expanded in-memory comparison found 10 pairs with identical positive
  and negative prompt bodies: four covered-celestial/hair-touch pairs,
  three grounded/relaxed outfit pairs and three silk/silk-crouch pairs.
  Their original recipes remain distinct; P8 owns checking graph inputs,
  future source edits and visual intent before consolidation. No workspace
  graph-equivalence or retirement is implied.

### Dec 1 Alpha order and labels audit

- Reviewed all 10 consumed humanoid Alpha shells, the unused older
  Prime-outfit shell, the FireRed Prime prefix and both Edit reference
  shells. The ordered Alpha Prime/outfit shell follows the refined Edit
  cascade: view and studio, camera, task and result, identity and figure,
  likeness, then outfit and appearance. Its template supplies the needed
  labels; photography pieces are self-describing. It can now select an
  optional final `face_policy`, as Edit does, without imposing repeated
  instructions on existing assemblies.
- Pose-driven Bare, footwear and celestial shells now emit selected studio
  component negatives as well as their positive slots, deduplicating exact
  component terms in template order. The no-view preservation path retains
  its existing behavior and does not gain those selected-view negatives.
- Legacy first-shot templates intentionally lead with task/identity before
  their view; selected-pose Bare, footwear and celestial templates lead with
  view/studio, then their edit, and retain a later identity anchor. This is
  an observed structure, not proof of relative model attention. P6 owns
  matched visual comparisons before further cross-template reordering.
- Corrected a real conflict: FireRed's Prime face-lock framing still required
  standing even for crouch. It now requests full-body framing without
  imposing a standing pose. The selected view supplies the pose; FireRed's
  extra identity anchor and any deliberate repeated likeness remain.

### Prompt-test maintainability across phases

- The user clarified that hand-edited JSON is data, not a fixed prompt
  snapshot, across all phases. The
  [quality contract](../../../guidelines/QUALITY-GATES.md#prompt-generation-tests)
  now calls for feature and selected-component checks, using controlled
  fixtures for exact replacement and negative behavior.
- Updated selected Edit, Alpha, Deluxe, Studies, Wardrobe and Scene tests
  to follow current component selections rather than hard-coded descriptions.
  Added fixture-driven checks for independent Alpha sections, changing
  hair/motion components, scene effects and optional lighting. Character
  Edit tests no longer require their independently editable assemblies to
  remain identical to generic assembly data.
- This is a bounded cleanup, not a claim that every legacy assertion is
  data-independent. P16 retains a further cross-phase review of remaining
  wording and same-data assumptions; preserve genuine behavior and
  same-input compatibility checks when converting them. This is not a new
  execution-spine selection.
- Final regression: `python -m unittest tools.generators.test_gen_prompt_extends
  tools.generators.test_deluxe_reference tools.workflows.test_comfy_workflows`
  passed 285 tests. `bin\validate.cmd --isolated --quick` passed 19/19;
  a separate schema check accepted a real `poseSource` and rejected an
  invalid type and path. The scaffold check found 1,011 planned, none
  missing, with the silk-kiss exception reported. All 121 original no-view
  prompt bodies matched their saved hashes. No workspaces or generated
  prompts were changed by these checks. `bin\check.cmd` passed on retry
  after two unrelated prompt files became accessible; the first attempt's
  end-of-file hook had encountered transient permission errors. A separate
  read-only hygiene check covered 1,020 untracked text files.

### Goal and boundaries

Use the component and template lessons from `0_Edit` to give each applicable
full-body `1_Alpha` recipe a standard A-pose and a three-quarter option, plus
other suitable studio poses where they serve the family. Preserve the purpose
of each sub-phase, recognizable facial likeness and a clear studio shot.
Provide an explicit way to bring longer hair forward over the shoulders when
that is the selected hairstyle, without assuming all source hair is long or
overriding an intentionally different identity or preservation choice.

Keep existing variants, files, inputs, generated images, manually selected
workflows and custom policies. New filenames should describe the phase and
pose, not use `audition`. Established names need a consumer-aware migration
before their removal.
The user asks for **structure and templates**, not a rewrite or wordsmithing
of instructions inside existing assembly or component JSON files. Prefer
additive templates, selections and assembly variants; if changing an existing
JSON instruction or replacing an existing workflow becomes necessary, make
that a separately reviewed decision. Do not copy all Edit instructions into
Alpha or treat every family as the same edit. `2_Studies` and later phases
are impact checks and possible future audits, not implementation scope.

### Inventory and source-chain findings

Counts are a Nov 30 snapshot of parseable, non-archive JSON under
[`data/art/_sets`](../../../../data/art/_sets), grouped by physical phase folder;
they are not a claim that every card is an appropriate full-body humanoid
candidate or that every workspace is installed:

| Group | Assemblies in `1_Alpha` | Family coverage and qualification |
| --- | ---: | --- |
| Angel Primes | 155 | 44 Prime, 45 Bare/base, 22 Footwear, 44 Outfits; female and male identities differ. |
| Drakn Sisters | 112 | 22 Prime, 30 Bare/base, 20 Footwear, 40 Outfits. Drakness is also routed to her own workspace. |
| Sovereign Females | 25 | 2 Prime, 4 Bare/base, 4 Footwear, 15 Outfits; includes existing component-selected pose variants. |
| Sovereign Males | 2 | Prime and Bare; a planned home, not an installed workspace claim. |
| Drakn Bound | 10 | Minimal humanoid `stage: pose` X-pose cards at the phase root, not Alpha-chain cards; no selected-photo or installed-home assumption. |
| Elder Dragons | 10 | Text-to-image dragon X-pose cards, not photo-relative human studio edits; require a separate species-appropriate assessment. |

The comparable `0_Edit` inventory contains 711 assemblies, all selecting
[`edit-cleanup-human.txt`](../../../../data/art/_templates/heroes/0_Edit/edit-cleanup-human.txt).
They all select view, background, lighting, photography, edit task, result
and likeness; 542 select a camera, and hair policy is chosen where appropriate.
Its ordered shell allows optional sections, custom anchors, and distinct
source-preserving versus pose-changing selections. These are selections, not
evidence of visual success. Reuse their vocabulary and placement rather than
assuming every Edit selection is suitable for a foundational Alpha image.

Of the physical Alpha inventory, 50 assemblies use the ordered
[`alpha-reference-human.txt`](../../../../data/art/_templates/heroes/1_Alpha/alpha-reference-human.txt)
and explicitly select view, background, lighting, photo style, camera,
likeness and hair policy. These include the generic Female Prime and Outfits
and ordered named-character Primes. Its required camera differs from Edit's
optional camera, its task/result and custom-anchor surfaces differ, and a
template must actually expose a selected slot. Map those differences rather
than blindly renaming slots. The other Alpha families still use older shells.

An assembly selects its identity, template, components, output and denoise;
[`gen_prompt.py`](../../../../tools/generators/gen_prompt.py) resolves identity
fields, selected pieces, inheritance and some stage defaults. A short JSON
is therefore not necessarily a short prompt. Template text, stage defaults,
identity defaults, literal or overridden slots, inherited pieces, custom
policies, positive/negative output and engine processing all matter.
[`art-card.schema.json`](../../../../data/art/_schema/art-card.schema.json),
[`art-piece.schema.json`](../../../../data/art/_schema/art-piece.schema.json) and
the [art reference](../../../../data/art/README.md) remain the data contracts.
Defaults apply only when the relevant token is exposed; background is already
a component even in the old pose template, but photography, pose, face and
some framing instructions remain static there.

[`scaffold_hero_core.py`](../../../../tools/generators/scaffold_hero_core.py) creates
the baseline Prime/Bare/Footwear recipes; the shared Writer skips existing
paths and outputs. [`scaffold_first_shots.py`](../../../../tools/generators/scaffold_first_shots.py)
adds missing female first-shot bases and writes by default; `--check` is its
read-only listing. Neither migrates existing cards. A change to scaffolder
defaults is not a migration of existing assemblies.

### Sub-phase assessment and pose coverage

| Family | Current intent and constraint | Proposed coverage and input |
| --- | --- | --- |
| `1_Prime` | Photo-to-foundation: the legacy female and male shells force square A-poses, full-body photography and a new hairstyle. Ordered Prime supports selected view and studio pieces. | Keep every existing baseline. Add a named three-quarter counterpart for each applicable Prime recipe, with standard A-pose retained or added where absent. Select photo or an explicitly chosen generated reference; do not silently repoint the baseline. |
| `2_Bare` and photo-first bases | Legacy Bare modifies a selected Prime and explicitly keeps its face, pose, framing and studio. First-shot neutral/base variants instead build directly from a photo and hard-code a square A-pose. Preserve-prime and legacy Bare have different identity policies. | Provide A and three-quarter paths for each applicable full-body result. For a preservation edit, select the matching posed Prime as input and preserve that pose; a filename alone cannot create it. For photo-first bases, create independently selected pose variants. Preserve each recipe's result and identity intent, and do not assume Bare is a mandatory step for all branches. |
| `3_Footwear` | Legacy Barefoot/Heels reuse the pose-construction template; newer footwear alternatives preserve a selected Prime, outfit and pose with a small foot adjustment. | Offer corresponding A and three-quarter results where footwear and input permit. Prefer pose-preserving edits of the chosen appropriate source rather than reconstructing pose; test flat-foot instructions against heels and other shoe pieces. Do not assume the same Bare or Prime filename contains both poses. |
| `4_Outfits` | Generic outfit adaptations can build from a photo; older celestial edits preserve a selected Prime and have a special input rule. Current generic recipes include A, grounded, relaxed and other poses. | Inventory every full-body outfit recipe and add the missing A/three-quarter counterpart without replacing intentional pose-specific recipes. Source-preserving or Prime-fed recipes must retain the intended selected input, clothing and identity semantics. Consider other existing studio poses only where compatible with the outfit and framing. |
| Phase-root Bound and dragon X-pose | Bound uses `stage: pose` and the shared male human shell; dragons use a distinct text-to-image template and identity. | Inventory and report explicit inclusion/exception per recipe; do not force a photo-input or human hairstyle on dragons. Bound variants require a supported pose-stage route and an available input/home before rollout. Species-specific design and installation are separately gated. |

For each applicable full-body assembly, build a **recipe-to-variant matrix**
with source path, family, original input intent, result, identity/hair policy,
existing A and three-quarter outputs, missing counterpart, applicable extra
poses and reason for every exception. Existing alternate poses do not
automatically count as the matching counterpart to a different outfit or
result. Treat preserving a selected three-quarter source and actively
constructing a three-quarter pose as different operations. List all proposed
new paths and collisions before writing; no unsupported blanket cross-product
or silently skipped family.

[`standing-a-pose.json`](../../../../data/art/studio/views/body/standing-a-pose.json),
[`grounded-three-quarter.json`](../../../../data/art/studio/views/body/grounded-three-quarter.json),
[`relaxed-three-quarter.json`](../../../../data/art/studio/views/body/relaxed-three-quarter.json)
and the Edit pose selections are reusable starting points. Their hand, leg,
camera, framing and negatives differ. Grounded currently demands both feet
flat and bans a raised heel, while the
[workflow runbook](../../../../workflows/README.md#shared-clothed-edit-recipes)
records that a lifted heel is acceptable for the referenced comparisons.
Do not silently treat that exact-contact wording as a visual acceptance
requirement; choose or design compatible pieces and review the result.
Additional relaxed/front or other studio options should be explicitly selected,
not imposed on every card or treated as a substitute for the requested pair.

### Likeness, hair and studio component map

| Concern | Current evidence | Proposed Alpha treatment |
| --- | --- | --- |
| Facial likeness | Edit selects source-relative likeness components; legacy Alpha writes its own face instruction. [Prime input guide](../../../art/prime-flows.md) notes FireRed's separate face lock. | Select an explicit face-preservation piece in each new compatible shell; retain distinct deliberate eye, skin, body and hair changes. Do not promise exact face reconstruction, especially where a source is partial. Compare Qwen and FireRed with actual fixed inputs. |
| Identity and hair | Legacy `HAIR_ESTABLISH` resolves identity color/style; [the Sister style](../../../../data/art/races/human/cosmetics/hair/down/center-part-natural.json) already specifies hair forward. The ordered [swept-reference piece](../../../../data/art/reference/appearance/hair-down-swept-reference.json) inherits [forward placement](../../../../data/art/reference/appearance/hair-down-reference.json). Other cards preserve incoming hair or select identity `HAIRSTYLE`; these are not equivalent. | Map source-preserve versus identity color, style, texture, length and placement separately. Reuse or extend compatible pieces so longer hair can fall forward and remain visible without covering the face. Respect short hair and intentional updos; a preservation-only edit should not silently restyle hair. Compare generated positive and negative instructions for conflicts. |
| View and framing | Edit and ordered Alpha select `VIEW` and camera independently; the old pose shell hard-codes an A-pose and full-body photo text. | Use a selected compatible view plus full-figure camera/framing; avoid contradictory square-facing, fixed hand/foot and pose-specific negatives. Keep the face visible and head-to-feet framing where intended. |
| Backdrop and light | Edit selects separate background and light; legacy default [grey-even](../../../../data/art/backgrounds/studio/grey-even.json) bundles studio background and lighting. Some preservation edits say to retain a grey setting. | For creation variants select background and lighting independently; for preservation edits preserve the actual selected source setting unless an explicit change is intended. Review bundled pieces before layering separate light. Changes to a shared piece only affect cards which select or inherit it and are regenerated. |
| Photo style and camera | Edit uses [beauty photography](../../../../data/art/studio/photography/beauty-85mm.json) and selects a framing where needed; legacy shells hard-code lens and photography. | Move reusable production details behind selectable slots in new or safely migrated shells. Audit overlap between photo-style lens and camera/framing so they do not conflict. Keep phase-specific edit/result drivers in templates. |
| Anchors and negatives | Edit and ordered Alpha support different optional/custom sections; exact component-negative deduplication is limited to those two templates. Legacy static negatives can contradict other poses. | Compare resolved positive and negative output, explicit custom anchors, empty optional slots and ordering. Use concise, targeted negatives and test semantic cues rather than exact editable prose. |

The FireRed [face-lock fragment](../../../../data/art/_templates/heroes/1_Alpha/firered-prime-face-lock.txt)
is prepended by [`engine_prompt`](../../../../tools/workflows/comfy_workflows.py)
for FireRed Alpha stems containing `_Alpha_1_Prime`. At audit time it asked
for a square-facing head and full-body framing; it now retains likeness in
the selected pose. New three-quarter workflows must
be checked **after engine transformation**, not just as generated text:
an engine-specific instruction can conflict with a chosen view. Existing
graphs remain unchanged until separately regenerated and deployed.

### Old or potentially unused material: candidates, not deletion authority

The following inventory checks direct repository assembly references and
identified code/configuration consumers; it does not prove that private,
installed, manually selected or frozen workflows have no dependencies.

| Item | Observed use | Disposition before any cleanup |
| --- | --- | --- |
| [female pose template](../../../../data/art/_templates/heroes/1_Alpha/pose-female-human.txt) and [male pose template](../../../../data/art/_templates/heroes/1_Alpha/pose-male-human.txt) | Female: 67 `alpha` and 465 `pose` cards; male: 12 `alpha` and 111 `pose` cards, including Bound. | **In use**, including Layers and phase-root poses. Do not globally change or retire for Alpha-only work. |
| [Prime outfit reference template](../../../../data/art/_templates/heroes/1_Alpha/prime-outfit-reference-human.txt) | Zero direct `_sets` assembly references in this snapshot; the [workflow runbook](../../../../workflows/README.md) still describes it. | Candidate for a full reference and compatibility audit, not removal. Frozen shared recipes bind retained generated Prime outfit prompts through [reference_prompt_bindings.py](../../../../tools/generators/reference_prompt_bindings.py); those prompts and existing recipe IDs need their own provenance and consumer checks. |
| [FireRed face-lock fragment](../../../../data/art/_templates/heroes/1_Alpha/firered-prime-face-lock.txt) | Zero assembly references, but configured in [workspaces.json](../../../../workflows/workspaces.json) and read by workflow generation. | **In use**; not an orphan template. |
| [Bare preserve-Prime shell](../../../../data/art/_templates/heroes/1_Alpha/bare-preserve-prime-human.txt), [footwear preservation shell](../../../../data/art/_templates/heroes/1_Alpha/footwear-preserve-reference-human.txt) and [celestial experiment shell](../../../../data/art/_templates/heroes/1_Alpha/experiments/celestial-experiment-human.txt) | One, two and four direct Alpha assemblies respectively. | Low usage is not unused. Retain the distinct preservation and input semantics. |
| [first-shot base templates](../../../../data/art/_templates/heroes/1_Alpha/experiments) | 22 assemblies each for neutral and bare bases, plus active scaffolder references. | **In use**. P8 owns any later retirement after replacement, reference mapping and acceptance; do not follow the scaffolder's old winner/removal narrative as current authority. |
| [relaxed front staggered piece](../../../../data/art/studio/views/body/relaxed-front-staggered.json) | No literal assembly reference found in the non-archive set inventory; it extends another view. | A possible reusable front/weight-shift option, not proven dead. Check indirect references, recipes and tests before classifying it. |
| [hair-down base pieces](../../../../data/art/reference/appearance/hair-down-natural.json) | No direct assembly selection of the base files, but the swept reference extends them and is selected by 37 set assemblies. | **In use indirectly** through `extends`; do not delete as apparently unreferenced JSON. |

Before any later retirement, inventory direct and indirect `extends`/`includes`
references, generator defaults and scaffolders, tests, documentation,
retained prompts, recipe bindings, curated/manual workflows, installed homes,
frozen batches and selected inputs. Record exact coverage and gaps, verify
replacement and recovery, then seek separate authorization. No source or
generated files are removed by this audit.

### Implementation sequence and measurable exit

1. **WFA1 + P14/P15: bind and classify.** Re-inventory all physical
   `1_Alpha` JSON and templates at implementation revision; compare representative
   `0_Edit` source selections, identity types and inherited components.
   Produce the recipe-to-variant matrix above, including Bound/dragon exceptions,
   A/three-quarter pair status, requested result, source role, face and hair
   choice, optional extra poses, custom policies and output paths. Record
   conflicts, unknowns and frozen references without editing existing wording.
2. **P15/P16: structure pilot.** Design additive, phase-specific shells and
   component selections using the existing schema and Edit vocabulary. Pilot
   generic Female, a named female identity and a male adaptive identity across
   Prime, photo-first base, a preserve-input Bare/Footwear case and Outfits.
   Keep A and three-quarter comparisons matched in identity, result, studio
   and input intent except for the pose. Explicitly document any family that
   cannot use a given pose or piece. Avoid invented default values or globally
   changing shared legacy templates.
3. **P16 + WFA1: repeat-safe coverage.** After pilot review, add eligible
   variants for each covered recipe and group through a supported, documented
   preview/check/apply workflow. Preview must show exact source, new JSON,
   prompt/workflow destinations, pose, input role and collisions; applying
   twice must not rewrite existing cards or duplicate outputs. Test
   [`art_layout.family`](../../../../tools/generators/art_layout.py) and output
   naming: current suffix-sensitive routing can misclassify a newly suffixed
   footwear/base variant. New IDs and output stems must be unique and land in
   the intended family; preserve existing reference prompt bindings.
4. **P11 + WFA1: preserve input routing.** Test photo, Prime and Bare roles,
   exact workflow overrides, the celestial exception and chosen alternate
   inputs in [workspaces.json](../../../../workflows/workspaces.json). A role names
   a configured file; it does not automatically select the corresponding
   A/three-quarter render. Preserve workspace-selected inputs and support
   deliberate user selection without replacing defaults.
5. **P16: validate before publication.** Fixture-render into isolated
   ignored scratch, not live prompt locations; the generator's normal
   `generate` writes output. Test resolved slot presence/order, inherited
   forward-hair selection, short/preserved-hair alternatives, distinct identities,
   face and intended changes, selected/omitted slots, compatible negative
   terms, custom anchors, full-body framing, unique destinations, male and
   female behavior, both engines' final prompts, and no unrelated legacy
   output changes. Test the coverage matrix: every applicable existing
   full-body recipe has the requested A/three-quarter pair or a documented
   reviewed exception. Favor structure and stable semantic cues over exact
   user-editable wording. Run focused generator/workflow tests, data checks
   and the quality gates required for any schema/validator changes.
6. **P6 / release gates:** inspect a bounded sample with chosen full- and
   partial-body inputs and record input, model, seed, denoise, prompt and
   output version. Compare likeness, hair placement, pose, face visibility,
   full-body framing and intended identity/outfit. Generated, deployed,
   rendered and human-accepted are separate states. Preview deployment and
   retain workspace-local recovery before any separately authorized publish;
   do not install to planned homes or alter images/selections implicitly.
   Review later phases only after this Alpha work and its impact evidence.

## Nov 27 cross-set parity expansion

**Status:** generated and deployed, not rendered or visually accepted. The user
asked for an audit of every `_sets` phase, then confirmed: "So expanding on all
phases is important for all sets." The rules and per-set results are in the
[art-data reference](../../../../data/art/README.md#angel-primes-the-clean-test-bed). Male video prompts
now use pronoun tokens in cameras, motions, default world, audio and constraints;
regenerating every video changed only male prompts.

Evidence: `bin\check.cmd` passed; generator and workflow unit tests passed (256).
`make --create --apply` reported 0 missing for every group. Add-only deploys
went to Angel Primes, Drakn Sisters and Sovereign Females; the
33 existing male Angel videos were prompt-patched with their inputs kept. Sovereign Males has no
installation. The Sister modern ports were first reverted, then restored when the
user asked for both contexts in every set: "It can be more than just videos - it's
really all aspects in the set that can support both character focused and behind
the scenes more modern workflows." `art_layout` no longer excludes the Sisters.

**Behind-the-scenes track:** a `backstage` realm, five backstage backgrounds and
two candid motions were added. For all 34 heroes, 408 cards were created add-only:
5 scenes, 2 showcases and 5 videos each, prompts generated with 0 failures. Graphs
were built with 0 missing. Deployed add-only: Angel Primes 264, Drakn Sisters 200
(120 BTS plus the 80 restored modern items) and Sovereign Females 12. The recipe is in the
[art-data reference](../../../../data/art/README.md#angel-primes-the-clean-test-bed).

- **PAR1 [dropped 2026-12-03 by user decision; render reviews of superseded content batches]** Render and review a sample from each new family (Sister
  motions and layers, male showcases, generic ports, scene videos) before
  promoting any result. Gate: R44 rendering selection.
- **PAR2 [dropped 2026-12-03 by user decision; render reviews of superseded content batches]** Tokenise the shared `showcase-photo-human.txt` pronouns and
  retire the male copy, if the template gains a pronoun mechanism. Gate: PAR1.
- **PAR3 [dropped 2026-12-03 by user decision; render reviews of superseded content batches]** Give generic Male a `0_Edit` ladder, deploying when Sovereign Males
  is installed. Gate: P20 male selection.
- **PAR4 [dropped 2026-12-03 by user decision; render reviews of superseded content batches]** Render one hero's backstage scenes, showcases and a video,
  and judge whether the costume, practical wings and production set read as a
  believable BTS still. Gate: R44 rendering selection.
- **PAR5 [dropped 2026-12-03 by user decision; render reviews of superseded content batches]** If PAR4 works, offer a `0_Edit` backstage background option
  and add more BTS props and poses. Gate: PAR4.

**Sovereign Females Model Portfolio:** the user asked for a non-character theme
for the generic Female testing ground: "life events and modern behind the scenes
images and the model runway, beaches, morning coffee, strolling downtown, posing in
a park, next to lakes, wearing many different outfits, both modern and theme based,
including super hero's, space, nature, under water". Then: "maybe for soverign
females we need like 40-50 scenes and supporting outfits as well", including
"significant backgrounds around the world - like the 7 wonders", dining, dancing,
balls, hotel rooms, office work, action scenes, "News casters, waitress, french
maids", jewelry and accessories, and held items such as coffee cups and wine glasses.
Two add-only batches created 306 files: 151 library pieces (backgrounds,
including the new `genre` background realm, plus outfits, props, jewelry,
headwear and motions) and 155 cards (37 photo showcases, 59 scenes and 59 videos)
in the families `modern`, `life`, `world`, `nightlife`, `work` and `genre`. The
validator, schema and `art_layout` learned the `genre` realm and the new families.
Evidence: 0 prompt failures after fixing missing `jewelry`/`legs_feet` slots,
`bin\check.cmd` passed, validator self-test 53/53, unit tests 258 OK, graphs
0 missing, 155 deployed add-only to Sovereign Females (380 kept on re-check).
Nothing was rendered. The recipe is in the
[art-data reference](../../../../data/art/README.md#angel-primes-the-clean-test-bed).

- **PAR6 [dropped 2026-12-03 by user decision; render reviews of superseded content batches]** Render a sample from each portfolio family (a showcase per
  mood, a scene and video per family) and flag looks that fail the identity or
  read as costume-shop. Gate: R44 rendering selection.
- **PAR7 [dropped 2026-12-03 by user decision; render reviews of superseded content batches]** After PAR6, retune the failing pieces and add more portfolio
  looks (hairstyle and makeup sessions, design-event fittings, more water and
  mountain shoots). Gate: PAR6.

## Nov 25 custom art policy review proposal

**Status:** the user approved the Background Custom pilot under spine WFC2 and
selected cross-phase implementation under WFC3. P15 owns source/slot
mapping, P16 the selected tested implementation, P21 ordering, P19/P20
workspace and manual-workflow integration, and P11/P12 plus rendering
R16/R44 input and lineage contracts. These holding tasks are not activated
by this proposal. User wording is preserved at the end of this plan.

**WFC2 initial result:** eight empty additive policies, one generic Female
Edit assembly, its generated prompt and Qwen repository graph were
implemented. WFC3 extends and populates that example. The
[data contract](../../../../data/art/README.md#custom-policies-across-phases) owns
selection and privacy. No workspace deployment, render or human visual
acceptance occurred.

**User-selected expansion:** spine WFC3 owns illustrative policy content,
shared reuse and the cross-phase implementation. The user asks for examples
and support beyond Edit, including Prime, later stages and schema attributes;
P15/P16/P21 remain the source-fidelity and broader acceptance owners.
Workspace deployment, visual review and unrelated manual sources remain
separate gates. The implementation must report unsupported cases explicitly
rather than equating metadata tags with emitted text.

**WFC3 delivery:** explicitly selected policies attach at existing or aliased
positive tokens, with append and bounded replacement modes. Shared body, skin,
hair and eyeliner examples are selected by separate Edit and Prime assemblies;
video has its own camera and world examples. Focused generator and workflow
fixtures pass, the three selected repository graph previews match generated
prompts, and isolated quick mutations pass. The
[data contract](../../../../data/art/README.md#custom-policies-across-phases)
records stage semantics and limitations, including unsupported arbitrary
metadata, preservation conflicts and MiniMax's missing negative widget. No
workspace deployment, image/video rendering or human visual acceptance has
occurred. WF1/P15/P16/P21 keep broader fidelity review; WF1/P19/P20 keep
workspace and manual integration gates.

### Inventory and limits

At revision `7791d0bec`, a read-only structural inventory covered all 47
active art prompt-template text files and 6,047 art assemblies in eight
groups, excluding archives. All assembly template references were inside
that template inventory; 44 different files were referenced. The scan
counted declared fields and tokens, not the semantic correctness of every
piece or rendered result. The separate video pipeline has 102 animation
assemblies and its own MiniMax prompt template; it is not included in the
6,047 still-art count.

The art assemblies include 726 Edit, 293 Alpha, 516 Head, 301 Hair, 463
Motion, 609 Pose, 490 Armor, 750 Clothing, 674 Showcase and 971 Scene
records, plus 174 card, 16 brand, 32 Polish and 32 Final records. These are
schema stage counts, not a one-to-one mapping to phase folders: Layers, for
example, can use the Pose stage. Of all assemblies, 4,874 declare named
`components` with 30,474 values: 25,755 piece paths and 4,719 literals.
Another 764 use the single `component` form. These counts do not include
defaults or identity-derived values.

There are 15 existing Edit policy JSON files, including separate result
policies for clearing props while retaining or removing jewelry. Shared
appearance, pose and background pieces already live under `reference/`;
lighting, camera/framing and figure pieces live under `studio/`. The
[art-data reference](../../../../data/art/README.md#pieces-that-build-on-pieces-extends)
owns their current composition rules. Piece `tags` are descriptive metadata,
not prompt instructions; a template token is a separate insertion point.

### Current options versus the proposed addition

Today an assembly may select one path or literal for a supported component
slot; a derived piece can `extends` a base and add or replace a field.
This can tailor one assembly without editing the shared base, but every
assembly selecting the derived piece inherits it. `+literal` in a component
is a specific default/other-field extension mechanism, not a general way to
append to that same slot's selected file. Gaze and expression have special
override behavior; other fields must not be assumed equivalent. A template
must actually emit a token for the selected slot. Optional template lines
are omitted when their tokens are absent; schema-valid arbitrary slot names
are not proof that their text appears.

**Broader recommendation for review:** make small, optional **supplemental policy
slots** at the meaningful positions in each selected template family, so
an assembly can keep its existing piece and add a user-authored refinement.
The selected WFC3 implementation supports explicit anchor-based use beyond
Edit; family-specific source fidelity remains open. Use existing pieces and
derived policies when they already solve a case; do not make a new workflow
for every detail. Only selected, nonempty refinements should contribute.
No placeholder instruction should reach a prompt or graph; an unused
refinement must leave current output unchanged.

### Candidate attachment map

The names below are **logical policy areas**, not a promise that every
template has each slot. The [custom policy contract](../../../../data/art/README.md#custom-policies-across-phases)
describes implemented selection and anchor behavior; semantic choices remain
specific to each family.

| Area and user intent | Existing attachment examples | Candidate custom tokens, position and limitation |
| --- | --- | --- |
| Edit task and result, including objects to clear | `EDIT_TASK`, `RESULT`, and sometimes `RESULT_OUTFIT` in ordered Edit/Alpha | `CUSTOM_EDIT_TASK`, `CUSTOM_RESULT` beside those sections; explicit selection enables additive policies. Do not equate remove-props with remove-jewelry. |
| Pose, view and gesture | `VIEW`, `GESTURE`, or `POSE` | `CUSTOM_VIEW`/`CUSTOM_POSE` and `CUSTOM_GESTURE` beside their matching section. Studies and motion use different meanings; motion `BODY` is not a figure description. |
| Background, light and camera | `BACKGROUND`, `LIGHTING`, `PHOTO_STYLE`, `CAMERA`, `FRAMING` | `CUSTOM_BACKGROUND`, `CUSTOM_LIGHTING`, `CUSTOM_PHOTO_STYLE`, `CUSTOM_CAMERA`/`CUSTOM_FRAMING` at matching sections. Many Studies and ordinary Scene templates lack distinct lighting or camera tokens. |
| Likeness and identity | `LIKENESS`, `FACE_POLICY`, identity-derived `FIGURE` and key-detail blocks | `CUSTOM_LIKENESS` beside preservation; distinguish temporary edits from permanent identity and avoid duplicating split key blocks. |
| Figure and skin | `BODY`, `BUST`, `NECK_SHOULDERS`, `SKIN_EDIT`, or `FIGURE` | `CUSTOM_FIGURE`, `CUSTOM_BUST`, `CUSTOM_SKIN` beside applicable text. Meanings differ by family and sex; do not replace identity or source-preservation choices implicitly. |
| Hair, eyes and expression | `HAIR_POLICY`, `HAIR_CHANGE`, `EYE_DETAIL`, `GAZE`, `EXPRESSION`, `FACE_POLICY` | `CUSTOM_HAIR`, `CUSTOM_EYES`, `CUSTOM_GAZE`, `CUSTOM_EXPRESSION` beside matching detail. Gaze/expression have special overrides; later stages may lack a separate hair or eye-color token. |
| Clothing, layers and accessories | `WEARING`, `UNDERLAYER`, `HEADWEAR`, `ARMS`, `JEWELRY`, `BACK`, `LEGS_FEET`, `HOLDING` | `CUSTOM_WEARING`, `CUSTOM_LAYER`, `CUSTOM_ACCESSORIES` beside the selected item. Layer-preservation can expose only `UNDERLAYER`; distinguish preserve, adapt and replace. |
| Setting, effects and companions | `BACKGROUND`, `REALM`, `EFFECTS`, `COMPANION`, `EYE_EFFECT` | `CUSTOM_SETTING`, `CUSTOM_EFFECTS`, `CUSTOM_COMPANION` in the matching section. Do not insert human wardrobe assumptions into dragon, card or brand templates. |
| Negative instructions | Matching `*_NEG` slots; card `overrides.negativeAdd`/`negativeRemove` | A targeted `CUSTOM_<AREA>_NEG` where supported, not one uncontrolled global list. Keep concise; templates also have static negatives, and FireRed may expose only positive text. |
| Finish and video | Finish uses `KEEP_LINE`; video uses `LOOK`, `TIMELINE`, `CAMERA`, `WORLD`, `CONSTRAINTS` and look negatives | Explicit anchor selection supports compatible finish and video refinements, not automatic inheritance; MiniMax does not consume negatives. |

The ordered Edit and Alpha reference shells deduplicate exact selected-piece
negative phrases in template order; that is not a general guarantee for
other shells or static negatives. A full semantic review of each family,
source wording, existing defaults and actual generated text remains P15/P21.

### Scope, storage and precedence to decide

| Scope | Existing or candidate home | Selection and blast radius |
| --- | --- | --- |
| General reusable | Existing subject-appropriate `edits/policies/`, `reference/`, `studio/` or wardrobe piece home; a clearly named custom subfolder is a proposal | Explicitly selected by an assembly; shared changes affect every consumer. Promote wording only after reuse is desired. |
| Character-specific | Existing `heroes/<group>/.../<hero>/` piece home | An assembly selects the piece. Distinguish an enduring identity feature from a workflow-only instruction; do not alter identity globally for a one-off edit. |
| One set/workflow | Literal in the selected assembly today, or a separately selected narrowly scoped derived piece | A separate policy JSON cannot simply be dropped into `_sets`: the validator treats JSON there as assembly cards. A change affects that assembly's next generated output, not other sets. |
| One run or private wording | No approved general private overlay/storage contract yet | Propose an opt-in, local/job-level source only after deciding storage, validation, provenance, recovery and promotion with the user and, where needed, Harbor. A Git-ignored source alone does not make generated outputs private. |

Proposed default: shared baseline and existing selected components remain
unchanged; explicitly selected supplemental text is inserted adjacent to its
target. Whether multiple general/character/set/job refinements stack, replace,
or require explicit ordering is **not decided**. Conflicting preserve/replace
instructions, selection collisions, missing files and unsupported insertion
points must be visible rather than silently dropped or auto-resolved. Show
the selected scope and effective order before any publication.

Tracked art data, generated prompt files and repository workflow graphs can
all contain the supplied text; deployed graphs can contain it too. Existing
output paths must not be assumed private, and manual/curated workflows and
`prompts/_edit` sources must not be overwritten. Decide which material may be
tracked or shared before generation. A private implementation must prevent
leakage into Git, logs and receipts while preserving reproducible selection
and safe recovery; its location and mechanism are not yet selected.

### Example and decision gates

For the Background Custom experiment, retain Basic's existing `RESULT` policy.
One option available today is a separate derived result piece selected by
that assembly, with user-authored extra clearing details. The proposed
alternative is an optional result refinement adjacent to the existing result
text, allowing the same base to stay selected. Neither option changes other
assemblies unless they select the same custom piece. If the selected static
assembly is regenerated, its existing prompt/graph changes; switching
refinements interactively per render, without a new static graph, requires a
separate job/UI contract and is not implemented.

1. **User review:** the first Edit pilot and its selected areas are approved.
   For broader expansion, choose per-assembly versus
   reusable selection, storage/privacy and how simultaneous scopes interact.
   Decide whether refinement appends, replaces, or allows explicit choices;
   decide any contradiction checks without pretending subjective wording can
   be classified perfectly. Neutral names are organizational, not a bypass
   of content or publication boundaries.
2. **P15/P21 mapping:** bind one selected `0_Edit` assembly and shell to
   exact positive and negative positions and source intent; compare existing
   defaults, aliases, optional lines and input roles. Keep all unselected
   assemblies byte-identical.
3. **WFC2 pilot / P16 later expansion:** add the smallest
   schema/validator/generator/template support required. Test absent/empty,
   one/multiple slots, scope isolation, missing references, incompatible
   slots, ordering, conflicting policy behavior, negative handling and
   unchanged existing output. No literal placeholder may be emitted.
4. **Workflow proof:** verify exact positive/negative prompt and graph
   fields, input role, output prefix and no unrelated graph changes for the
   chosen engine. The workflow builder parses generated prompt blocks;
   some engine-specific transformations apply. Preview writes, deployment
   and backup separately. Never use composite refresh launchers as a
   read-only prompt preview.
5. **Acceptance and later expansion:** a user-approved bounded workspace
   deployment and visual comparison are separate gates; a passing fixture
   does not establish a good image. Only after the first slice is reviewed
   map Alpha, Studies, Layers, Wardrobe, Scenes, Finish and video families.
   Dynamic jobs, result lineage and eventual `zz_shots` replacement retain
   their existing owners and do not follow automatically.

## Nov 25 phase organization reset

The user selected a cross-phase organization pass before testing. Spine
WFO1-WFO4 own the selected executable work and WFM1 retains motion acceptance.
The inventory below is a starting point, not an implementation claim:

- The old Angel Primes generic Male tree held 40 workflows, six under Bench.
  The user explicitly authorized cleanup before the planned Male workspace
  exists. A previous 40-file Female backup differs in output prefixes; all 40
  full graphs match after the exact `angel-primes` to `reference/manual`
  prefix mapping. WFO1 retired the Angel Primes copies using the supported,
  explicitly scoped planned-home option, and verified the workspace-local
  original-byte backup receipt `20261125-105632-245153`. Repeat preview found
  zero; empty legacy folders were removed, other/manual trees untouched.
  The Male scaffold check reports all 20 baseline assemblies present. The
  planned home remains uninstalled.
- WFO2 relocated 44 assemblies and prompts from 22 `1b_Experiments` trees
  into their `2_Bare` family folders. Their original-photo input behavior and
  prompt text are preserved. All 88 repository graphs differed from verified
  preimages only in output prefixes; repeat generation found them unchanged.
  Patched and moved 92 installed graphs, preserving their inputs and all other
  graph content; workspace-local backup receipts were verified: Female
  `20261125-110457-988519`, Angel Primes `20261125-110459-538633`,
  Drakn Sisters and Drakness `20261125-110506-754821`. Repeat Alpha tidy
  preview found zero moves. Workflow-scope tests and routine checks passed.
- WFO3 moved the 84 celestial edit assemblies and prompts from 21 old trees
  into `4_Outfits/celestial`. The edit variants retain Prime input, distinct
  from the photo-based generic covered outfit. Generated prompt parity and
  168 graph changes were checked against preimages; only output paths and
  prefixes changed. The 176 installed graphs retained their inputs and all
  other content and were moved after verified local backups: Angel Primes
  `20261125-111451-125577`, Drakn Sisters and Drakness
  `20261125-111504-133122`. Repeat Alpha tidy found zero moves. Workflow-scope
  tests and routine checks passed.
- The generic Female `4_Outfits` retains four direct source-preserving
  variants and now groups 11 others: two celestial, two dresses, three gowns
  and four sets. Their prompts regenerate identically and their 11 Qwen graphs
  differ only in output prefixes; Prime-edit celestial variants remain
  distinct from these photo-input adaptations. All 11 installed copies were
  backed up and moved, with inputs and other graph content unchanged. Verified
  Female backup receipt: `20261125-112405-481316`; repeat Alpha tidy found zero.
  Focused prompt and workflow tests passed. No FireRed generic outfit graphs
  existed to move.
- Coverage assessment: all 11 named Angel Primes and all 10 named Sisters
  have four existing celestial edits each; the generic Female has the 15
  variants above; the planned generic Male has no Alpha outfit variants.
  Other wardrobe studies exist separately in `4_Wardrobe`. No unreviewed
  Female source adaptations were copied to named or Male identities; decide
  additions after human results rather than imply untested equivalence.
- There are 385 `x-pose` assembly filenames under `3_Layers`, across Angel
  Primes, Drakn Sisters and both generic sets; this exact check found no
  `x-head` assembly filename there. Audit graph/output names and other phases
  separately. Do not globally erase `X_Pose`/`X_Head`: historic input and
  finals aliases still depend on them.
- WFO4 also owns the full phase-by-phase JSON filename audit and current-name
  correction. The two Female `female-prime-input-alpha-*` footwear assemblies
  are distinct Prime-input auditions, not duplicates of the Bare-input
  footwear; preserve their input-role overrides and prompts when renaming.
  An initial all-set filename/ID inventory found 44 `1b` and 84 `2b` Alpha
  IDs, 385 Layers `x-pose` IDs, and 70 filename/ID mismatches in Studies:
  69 are Drakness short hair/motion filenames, and one is the Female head
  denoise audition. These are audit candidates, not proof all require renaming;
  inspect consumers and collision/alias behavior before changing them.
  A separate set-identity prefix check also found 50 Drakn Bound filenames
  using shorter hero aliases than their containing directories; do not rename
  those aliases without tracing identity, output and consumer dependencies.
  The 102 animation assemblies have no filename/`animId` mismatches. These
  mechanical inventories do not replace the remaining semantic naming review.
  The two Female footwear audition assembly filenames and IDs now follow the
  `female-alpha-<footwear>-prime-input-audition` order; their existing prompt,
  workflow names and Prime-input overrides remain unchanged. Focused routing
  and prompt tests passed. The wider filename rollout is summarized below.
- WFO4 naming rollout: 385 Layers assemblies and prompts and 419 existing
  repository graphs now use `Layer`; 454 installed graphs were renamed with
  selected inputs and all other graph content unchanged. Verified workspace
  backup receipt `20261125-114313-705696` covers all four affected homes.
  The 55 Head assemblies and prompts and 47 existing repository graphs now use
  `Head`, including the consistently named Female denoise audition; 47
  installed graphs were similarly verified, receipt `20261125-114809-997735`.
  Twenty Head assemblies in planned Drakn Bound and Elder Dragons had no
  repository graphs before this rename; no new graphs or workspaces were
  created for them. Old saved workflow names retain tested alias resolution;
  original images, curated/manual workflows and their historical names remain.
- The 69 Drakness hair/motion filename mismatches were aligned with their
  existing `artId` without changing bytes or outputs. No filename/`artId`
  mismatches or duplicate `artId`s remain in the current art sets. The 50
  Drakn Bound filenames already match their IDs and the short names used by
  their output heroes; their full directory names identify the same heroes.
  Those meaningful short aliases are retained rather than changing identity.
  Source preimages and manifests for the three latest migrations are retained
  under ignored `tmp`; installed backups are separate and receipt-verified.
  All 440 renamed Layers/Head prompts matched in-memory generation, and
  repeat Layers/Head tidy previews reported zero moves.

For each migration, inventory references and collisions before writes; keep
manual sources, chosen inputs, old images and frozen receipts. Update data,
scaffolds, path parsing, generated prompts and graph prefixes as one coherent
slice, then test and preview deployment. Back up installed changes and verify
their destination and preserved fields. Input availability, rendered results
and human feedback are separate gates.

## Nov 25 generic namespace simplification

The user requested dropping the redundant generic `alpha` division across
source, workspace and output paths. The 107 Female and 20 Male assemblies
now live under `data/art/_sets/sovereign-females/female` and
`data/art/_sets/sovereign-males/male`; their existing identity definitions
also moved to the matching groups. Their active prompt and repository
workflow groups now match. The existing `1_Alpha` phase remains intact.
All 127 active prompts were compared in memory against their generated
content before and after the migration; their text is unchanged.

## Nov 25 motion studies migration

**Installed rollout:** the user authorized deployment and manual cleanup.
Scoped patch and tidy installed 15 Sovereign Females, 300 Angel Primes, 148
Drakn Sisters and 26 Drakness motion graphs. Workspace backup receipts
`20261125-103120-062199`, `20261125-103120-064260` and
`20261125-103120-066736` (the last in both Sister homes) verified all 489
preimages. Every installed graph was compared with the expected patch of its
backup, including preserved input selection and the new Studies destination.
Repeat deployment previews report 489 aligned; repeat scoped tidy previews
report zero moves. Empty old Bench trees and empty generic Female alpha trees
were removed individually. Manual `zz_` work and existing images were not
moved. At that point forty old Male copies remained in Angel Primes, six under
Bench; their later authorized retirement is recorded above. The Female Prime
and A-pose inputs are absent from its local
ComfyUI input directory; rendering and human acceptance remain open.

The user selected `2_Studies/motions` as the home for motion tests across all
sets, including scaffolds, generated prompts and workflow routing. Spine WFM1
owns execution and installed-workspace guidance. Retain the `motion` stage and
existing prompt semantics; preserve manual work, existing images and frozen
receipts. Inventory each workspace and preview before any installed changes.
The inventory found 463 motion assemblies and prompts in four groups, with
463 matching generated Qwen workflows and six FireRed test workflows.

The source and generated repository migration is complete; every prompt
matches both its preimage and current in-memory generation, and each graph
was checked to differ only in SaveImage prefix fields. The generic scaffold
finds all baseline cards. Before rollout, scoped tidy preview identified 26 Drakness, 306
Angel Primes, 15 Sovereign Females and 148 Drakn Sisters workflows to move;
planned and unavailable workspaces were skipped. At that preview point no
installations, existing images or manual work were changed. The [runbook](../../../../workflows/README.md#updating-existing-motion-installations)
describes backed-up patch deployment and filtered tidy as separate steps.
The unfiltered Angel Primes count includes six old Male clones; group-scoped
tidy excludes those until the planned Male workspace exists and the copies
can be handled separately.
The supported workflow regression selection passed, followed by 119 routing
and CLI tests after the final scoped-tidy changes. The group deployment and
tidy launchers were previewed against the real installations; a fixture
proved the scoped tidy launcher applies without moving other groups.

## Nov 25 generic workspace relocation evidence

The 132 installed Female graphs were relocated to `Female/<phase>` in
Sovereign Females. Only SaveImage prefixes were changed to the
`sovereign-females/Female` namespace; a full-graph comparison against
workspace-local backup receipt `20261125-092206-849872` verified the other
fields, and the backup checker verified all 132 hashes. Existing image
outputs were not moved. Thirteen reference-bound Female prompts are retained
byte-identically at their new dedicated-group paths; reference consumers were
rebound and the old copies removed. Twelve reference-only prompts are excluded
from generic workflow discovery and their obsolete generated Qwen graphs
removed; the retained Prime remains an active workflow.
The output organizer does not sweep legacy unscoped folders for these groups.
Sovereign Males remains planned and no Male workspace was installed. Its 40
cloned graphs in Sovereign Females were removed only after comparison with
their repository graphs and verification of workspace-local backup receipt
`20261125-093351-366767`. Thirty-four captured Female candidates were moved
byte-for-byte into their dedicated repository group; manual `Reference` and
`zz_shots` work, other captures, frozen receipts and named-character workflows
remain untouched. The configured Female photo and Prime input are
still absent from the running input root. Human visual acceptance remains
open; reload the ComfyUI workflow list before testing.

The separate `bin\scaffold-generic.cmd` defaults to preview; `--check` reports
missing baseline cards and `--apply` creates missing cards without replacing
existing ones. Angel scaffolding no longer supports `--alpha` or includes the
generic sets in `--all`. The Female setup preview reports 132 aligned and zero
missing, but also proposes copying 34 historical candidates; review those
separately before applying. The Qwen make previews report 108 Female and 20
Male unchanged. Male remains planned and is not deployed.

Final verification: 289 focused generator, workflow, reference and isolated
validator tests passed, as did `bin\check.cmd`. All 127 assembly prompts match
their pre-migration bytes and in-memory generation; all 13 bound prompts match
their preimages. Full-graph comparison against the Female backup verified the
132 installed graphs differ only in SaveImage prefix fields. Both workspace
backup receipts passed verification. Scaffold preview and `--check` found no
missing baseline cards; fixture apply and repeat apply preserved existing
cards. The Male deployment preview skipped its planned workspace.

## Nov 25 generic source-set separation

Historical intermediate state, superseded by the namespace simplification
above; old paths and routing below describe the earlier step only.

The user clarified that generic source assemblies, not just workspace
routing, should leave Angel Primes. Female now lives at
`data/art/_sets/sovereign-females/alpha/female` (107 cards) and Male at
`data/art/_sets/sovereign-males/alpha/male` (20 cards). Both retain their
existing generic identity files, art IDs, component selections and current
legacy prompt destinations. `legacyPromptRoots` explicitly scopes these
temporary bindings; reference prompts and manual sources are not moved or
deleted. Both groups retain the old cinematic realm and scene-family layout.
An in-memory pre-move comparison confirmed all 127 prompts remain
byte-identical with those group defaults. The generic scaffolder now writes
new cards to the respective source sets instead of recreating the old trees.

Sovereign Females remains active and its generic Female routing is unchanged.
Sovereign Males is registered as planned, including its legacy Male route;
no install, deployment or activation was performed. The 48 duplicate generic
Female workflows were removed from Angel Primes only after full-graph
comparison against the Sovereign Females copies, allowing the explicit
`angel-primes=reference/manual` output-prefix mapping. Their workspace-local
backup receipt `20261125-090507-686298` verified all 48 original hashes;
the repeat cleanup preview selects none. Sovereign Females retains 132 generic
workflow files across Edit, Alpha, Studies, Layers, Wardrobe, Scenes and
Bench. The configured generic photo and Prime input are absent from its
actual running input root; no inputs or images were copied. The 127 relocated
assemblies still generate byte-identical existing prompts in memory. Focused
regressions passed 241 tests and isolated validator mutation tests passed
19/19. No renders or visual acceptance were performed.

The eventual prompt and
repository-workflow namespace migration, reference-consumer reconciliation,
Male installation and human render acceptance are still open under P17/P19.
The source-set move alone does not close those tasks.

## Nov 24 source comparison and integrated workflow work

### Nov 24: generic workspace and character direction

The user clarified the target: **Sovereign Females** is the generic testing
bed across the existing Female phases and later the home for lower-level
female cards. The current starting suite is the generic `alpha/Female`
suite in Angel Primes, not the named Angel characters. After that, make
`0_Edit` available for assigned characters with correct character names,
phase/family output paths and character-specific definitions where a recipe
selects changes. Source-preserving operations remain distinct from selected
character overrides. The user authorized autonomous decisions with a record
for review; this does not authorize removal of legacy artifacts or changes
to Harbor's libraries.

Read-only inspection found the Sovereign Females installation already exists.
Its `alpha/Female` workflow tree has 48 existing workflows across Alpha,
Studies, Layers, Wardrobe, Scenes and Bench; it has no deployed `0_Edit`
workflow in that tree. Its `Reference`, `zz_shots`, other existing files and
the Angel Primes copies are not migration scratch. At that initial inspection, the source Female set
had 18 Edit, 16 Alpha, nine Studies, two Layers, two Wardrobe,
two Scenes and three Bench assembly cards. It has no Female Finish or Video
assembly in this set; do not imply those phases are populated.

Eight previously absent supported Edit prompts and their Qwen workflow
files were created additively in the existing repository locations after
an in-memory prompt preview and exact workflow preview. Existing generated
files were not overwritten. Read-only verification compared all eight
workflow prompt pairs and photo-input selections with their source prompts
and configuration; a repeat build preview reports eight unchanged. The
namespace transition now directs newly rebuilt generic Female workflows to
`sovereign-females/alpha/Female`, without changing their `angel-primes` source
group, reference-job prompt paths or final-asset group. The organizer leaves
legacy output files in place. A targeted `--mode new` deployment installed
exactly those eight under the Sovereign Females `0_Edit` tree; their installed
bytes, prompt pairs, configured input names and prefixes were verified against
the repository. No existing workspace workflow, input or image was changed.
They remain source-inspired adaptations, not visually accepted results.
The ten remaining Edit assemblies now write distinct audition or
purpose-named outputs rather than overwriting the bound legacy prompts.
Their workflows were previewed and installed additively, and all 18 active
Edit assemblies were checked against their installed graphs, prompt pairs,
configured inputs and output prefixes. The four Deluxe and Full output names
no longer imply an outfit instruction they do not uniformly select.
The prompt generator retains the bound legacy prompts during orphan cleanup;
the reference runner and generator share one binding registry.

**Deluxe decision:** the four new Deluxe adaptations were generated and
installed before the old P18 manual-only gate was reconciled. The user has now
explicitly removed that gate. The manual drafts and older workflows remain
preserved; each supported adaptation still needs its source comparison,
ordinary input/render authorization and visual acceptance. No Deluxe render
was run.
Four separate generic Deluxe pose auditions now adapt the saved side,
relaxed, resting and seated hand/leg cues into neutral independently
selectable view pieces, paired with the high-angle environmental camera.
The relaxed and seated alternatives select heels; the other two do not.
They retain jewelry, select no outfit and do not replace the four earlier
auditions. After checking destination collisions, their prompts and graphs
were generated and installed with `--mode new` in Sovereign Females.
Installed bytes, prompt pairs, configured input names and output prefixes
were verified; repeated build/deploy previews reported four unchanged/kept.
These are source-inspired alternatives, not exact equivalents. The input
is absent, and source review, rendering and human acceptance remain open;
see the [omissions ledger](../../../art/prompt-migration-omissions.md).
The anatomy-note review now maps each of the 18 body-shape and eight
figure-detail entries to a nearest reusable neutral component and names
remaining independent cues in the same ledger. These are approximations,
not automatic identity changes. A
separate sidelong gaze can be selected without a head or pose change. The
hair-note inventory now maps all 12 style entries to existing or newly added
opt-in hair pieces; their stage compatibility and remaining differences are
recorded in the ledger.
The 12 lighting entries are mapped to approximate independent light choices,
including opt-in soft-overcast, colored-neon, reflected-water, warm-vanity and
high-key lighting. These choices do not select a location or atmosphere and
have not been visually accepted.
The five gaze and five micro-expression notes are mapped separately; two new
opt-in expressions do not impose a gaze. They do not change existing cards.
The five camera notes now have individual mappings, including an opt-in
canvas-expansion piece that preserves the source camera angle and describes
newly visible content as synthesized.
Four environmental notes now have separate opt-in scene/showcase effects;
they add no automatic weather, background or character selection.
The 12 skin-finish/complexion notes are individually mapped to neutral
finishes or recorded as unmapped; complexion remains a separate choice.
The ordered Alpha shell accepts the same optional skin-finish slot as Edit.
All 46 existing non-opting-in Alpha reference assembly renderings were
compared in memory and were byte-identical.
The 12 makeup notes are individually mapped to existing approximate pieces,
with stage restrictions and bundled choices recorded rather than broadened.
The 12 facial-structure notes are mapped only to approximate expressions:
facial structure and age are not changed by those selections.
The 12 silhouette/posture notes are mapped to separate frame and motion/view
choices where available; bundled gestures, props and missing actions are
called out rather than silently selected.
The 12 wardrobe notes now distinguish partial existing garments from missing
materials and cuts. Four opt-in wool, mohair, poplin and denim tops are
available without automatically selecting other garments or changing a
character.
The five hand/gesture notes are individually inventoried; separate opt-in
gesture pieces now address those hand details without bundling whole poses.
The four neck/shoulder notes now map to separate opt-in details in the
ordered Edit and Alpha shells. They do not automatically change a character;
647 non-opting-in Edit/Alpha assemblies rendered byte-identically against
their prior templates. Focused positive/negative slot tests passed; lighting
and visual equivalence remain open.
The eight saved Bare-named Edit graphs now have explicit ledger entries with
matching non-sensitive source sections, partial alternatives and exclusions.
This is not a clause-by-clause or visual equivalence finding.
Ten `1_Alpha/4_Outfits` assemblies were also generated additively after
checking that every prompt destination was absent and previewing their
content in memory. All ten workflows were created and deployed with
`--mode new`; installed bytes, prompt pairs, configured input names and
`sovereign-females` output prefixes were verified. This includes three
source-fabric-and-colors variants. Older Prime outfit prompts and their
reference bindings were not replaced.
The two covered Celestial alternatives now explicitly replace the previous
outfit while retaining its colors, rather than only asking to adapt it.
In-memory previews showed only that sentence changing. Their installed
prompt patches have verified workspace-local backup receipt
`20261124-234623-037324`; comparisons against the backups and repository
graphs found only that sentence changed, and repeat previews were aligned.
This does not establish that the model will eliminate source-garment bleed.
After the input-role and reusable-light additions and this prompt change, the
focused generator, Deluxe and workflow suites passed 204 tests. The isolated
validator smoke passed 19/19 after the workflow schema change, and the routine
check passed. These checks do not close the remaining source audit or visual
acceptance.
The generic Prime assembly likewise writes a separate `Prime_Audition`;
its first-shot photo-template routing and installed graph were verified. The
older Prime prompt and workflow are retained; cleanup protects the old prompt.
This audition is not automatically a finalized Prime input.
An additional covered Alpha figure audition uses the source-inspired
A-pose, studio setup, neutral figure selections and a one-piece swimsuit.
It reads the configured Prime role and uses `0.9` denoise, while the two
saved Bare graphs use `1.0`. Its repository prompt and graph were generated
and installed additively; installed bytes, prompt pair, input, denoise and
output prefix were verified, with repeat previews unchanged/kept. It is not
an equivalent Bare result or an automatic downstream replacement. Source
input selection, negative comparison, rendering and visual acceptance
remain open; the manual sources and legacy Bare chain were not altered.

**Remaining publication gates:** a prior full Female build preview reported
36 older repository workflows requiring updates. Do not blanket-update them: compare
their source content, installed graph changes and legacy bindings first, then
preview a non-removing, workspace-local-backup transition. A read-only
comparison found that all 36 repository prompt pairs still match their
generated prompt files; 24 have matching installed workflow names, while
12 do not. The 24 installed graphs have the same prompt pairs but use
`reference/manual` prefixes rather than their repository's old
`angel-primes` prefixes; one also has a different input selection. Preserve
these choices: the reference runner's `manual-prefixes` operation deliberately
uses `reference/manual` for cloned Angel Primes workflows. The shared
reference recipe registry also names several legacy Edit and Prime prompt
paths directly. All ten former generic Edit destinations are bound in that
registry; they remain intact while the current assemblies use distinct paths.
The later 36-workflow preview was reproduced in memory against the exact
current graphs. Each proposed repository update changes only the output
prefix; prompt pairs, inputs, denoise and all other graph content remain
unchanged. This does not authorize applying the updates or overwriting the
installed reference prefixes and input selection. One broader eye-detail
preview would also have selected a protected legacy graph; the applied
selection used exact stems and excluded it.
Reconcile these consumers before replacing or redirecting them. This comparison does not establish that the generated
prompts match the revised art assemblies. The correctly
spelled workspace input folder is absent. The configured Female photo exists
in the Angel Primes input root, but not in the existing differently spelled
Female folder; it was not copied or silently substituted. Select and stage an
authorized input separately before rendering. Rendering and visual
acceptance remain separate. The generator, Deluxe, workflow and
reference-execution suites passed 200 tests; isolated validation smoke
passed 19/19. These tests do not establish rendered quality.

**Character research:** Angel and Sister assemblies are primarily scaffolded
from character identity files and shared pieces, with additional kit and
hand-authored selections; they are not all manual ComfyUI copies. The current
generic Edit assemblies alone do not provide character coverage: selected
generic figure pieces would otherwise override each character's build.
An isolated neutral fixture demonstrates identity token resolution. An
additional Angelica Enhance Basic pilot now selects her identity hair, eyes,
skin and individual `FIGURE_FRAME`, with a separate neutral figure detail;
it preserves source pose and scenery, and does not select a replacement outfit. Its
prompt and workflow were installed additively in Angel Primes; the installed
bytes, prompt pair, character photo input and output prefix were verified.
The configured photo is present in that workspace's input root. This is one
implemented pilot, not complete character coverage or visual acceptance.
An Angelica Background Basic pilot was subsequently installed additively.
It selects her identity hair, eyes, skin and frame, a separate neutral figure
detail, and the source-inspired studio backdrop and prop/jewelry removal.
Its conditional clothing-only preservation policy avoids conflicting with
accessory removal and does not add an outfit. Installed bytes, prompt pair,
character output prefix and the existing configured photo were verified.
This is another audition, not proof of equivalence or visual acceptance.
The generic and Angelica Enhance Basic auditions now also conditionally
continue incoming clothing into newly visible areas. This follows the saved
Basic source's existing-outfit intent without forbidding the extension that
the selected camera requires or retaining removed accessories. Both
installed graph patches were verified against backups
`20261124-191220-707368` and `20261124-191220-708527`; other settings, input
choices and output prefixes were preserved.
The standard, Basic and Bust generic Background auditions now also select
conditional clothing-only preservation, matching their saved outfit intent
without retaining accessories the source removes. Their three installed
graphs and the Angelica pilot were prompt-patched and checked without changing
other graph settings, inputs or output prefixes. Workspace backup receipts
`20261124-190851-753019` (three Female) and `20261124-190851-749491`
(Angelica) were verified. An exact filter avoided the legacy Background
Basic graph and its retained prompt binding.
An input-readiness census found all 11 female Angel identity files and all
10 Sister identity files have configured photo names present in their
respective configured workspace input roots. Presence is not identity or
visual acceptance. Angel identity notes are not uniform: for example,
Azaline describes appearance wording as adaptive to the source, while
Angelica describes fixed Prime colors. Do not copy Angelica's appearance
override policy to every character without resolving each family's intended
source-versus-character behavior. No Sister workspace was changed.
An Azaline Background Basic pilot was installed additively in Angel Primes:
it selects her individual frame and a neutral figure detail while preserving
incoming hair, eye color, skin tone and facial identity, reflecting her
adaptive-appearance note rather than forcing palette values. Its installed
bytes, generated prompt pair, character output prefix and existing selected
input were verified. This is a second character-policy example, not visual
acceptance or authorization to assume every family uses the same policy.
The same Background Basic adaptation was then extended additively to
Camaris, Gavrielle, Haniya, Nyxene, Ravaelle, Remiah, Sammara, Sandalyn and
Seraphine. Their identity notes explicitly share Azaline's adaptive
appearance guidance; each assembly resolves its own `FIGURE_FRAME` while
preserving source appearance and clothing if present. Exact target and
configured-photo checks preceded generation; each new graph was previewed and
installed with `--mode new`. Installed bytes, prompt pair, selected photo and
character-specific output prefix were verified for all nine. At that
checkpoint this covered Background Basic for the 11 female Angels, not
their other Edit families or the Sisters. These remain unrendered
auditions; the shared neutral figure detail and source fidelity still need
human review.
Standard Background, Background Bust and relaxed three-quarter pose were
also extended to all 11 female Angels as 33 separate auditions. They retain
the generic families' source-preservation policies rather than imposing a
character palette or general body frame; Background Bust deliberately
selects a neutral reusable figure detail rather than an identity-specific
one. A representative character was validated before expansion, and
fixture comparisons cover every resulting prompt against its generic
family. All exact targets were collision-checked, creation and `--mode new`
deployment were previewed, and installed bytes, prompt pairs, selected
photos and output prefixes were verified for all 33. These are unrendered
adaptations, not full character Edit coverage or identity evidence.
Cleanup, Cleanup Basic and Cleanup Enhance were extended to the same 11
female Angels. Each replaces the generic frame with the selected identity
frame while retaining its family's existing source-relative choices,
including the intentional slight tan increase and the outfit treatment.
The neutral figure detail remains independent and requires review. A
representative identity was checked before expansion; tests verify all 33
assemblies retain the other selected components and resolve the individual
frame. After exact collision checks and creation/deployment previews, the
33 graphs were installed additively and their bytes, prompt pairs, selected
photos and output prefixes verified. They are unrendered auditions, not
proof that the source adaptations or figure choices are visually correct.
Background Enhance now conditionally continues incoming clothing into the
new full-length view rather than leaving existing clothing unspecified.
The generic installed graph was prompt-patched with workspace backup receipt
`20261124-195800-055392`; its prompt widgets were the only graph changes.
Background Enhance and Background Plus were then extended additively to all
11 female Angels, each using its identity frame. Plus selects the existing
source-color replacement outfit; Enhance does not select a replacement.
Both retain a neutral figure detail. A representative identity was tested
before the batch; all 22 assemblies were fixture-checked and their exact
creation and new-only deployment previewed. Installed bytes, prompt pairs,
selected photos and output prefixes were verified for all 22. These are
unrendered auditions, not evidence of source equivalence.
Four Deluxe pose adaptations and Full extension were extended additively to
all 11 female Angels, each selecting its identity frame and the existing
neutral figure detail. Deluxe retains its existing no-outfit-selection
behavior; Full continues the existing outfit and scenery. The user's removal
of the former Deluxe manual-only gate does not imply source or visual
acceptance. A representative identity was tested before expansion; tests
verify all 55 assemblies retain their other family selections and resolve
the individual frame. Exact creation and new-only deployment were previewed
after collision checks, and installed bytes, prompt pairs, selected photos
and output prefixes were verified for all 55. No render was run.
Enhance Pose now conditionally continues incoming clothing while retaining its
selected new expression; the generic installed graph was prompt-patched with
verified workspace backup receipt `20261124-200707-496444`, with no other
graph changes. Enhance Plus and Enhance Pose were then extended to all 11
female Angels. Angelica selects her identity appearance; the other ten
preserve source hair, eye color and skin tone in accordance with their
adaptive identity notes. Pose deliberately selects its new expression;
Plus selects the source-color replacement outfit. Fixed and adaptive
representatives were tested before expansion. All 22 creations and
new-only installs were previewed; installed bytes, prompt pairs, selected
photos and output prefixes were verified.

A subsequent read-only census verified all 18 generic Edit variants then present
have character-named assemblies, generated prompts and installed graphs for
each of the 11 female Angels: 198 graphs total, including the earlier pilots.
All 198 installed bytes, prompt pairs, configured photo selections and output
prefixes were checked. This is coverage of the current adaptations in Angel
Primes, not every assigned character, source fidelity or visual acceptance.
The neutral figure detail is not identity-specific. Sisters and other
workspaces were not changed.
The 18 current Edit adaptations now also have Drakness assemblies, prompts
and graphs in the repository only. Background Basic and Enhance variants
select her identity appearance and frame; the two pose auditions preserve
source appearance and physique. Other variants follow their corresponding
Angelica family's selected preservation and figure policies. The choice to
use Drakness's identity palette is provisional, based on her identity file's
source-of-truth note; unlike the adaptive Angel notes, it does not explicitly
resolve edit-specific source-versus-palette behavior. Do not generalize it to
other Sisters without review. All 18 prompt pairs, configured input names and
character/family output prefixes were verified; both configured Sister homes
have the selected input. A repeat build preview reports 18 unchanged.
These are unrendered auditions, not authorization to deploy to either home or
proof of source fidelity. The neutral figure detail remains separate from
Drakness's identity frame.

The other nine Sister identity files were reviewed before extending those
same 18 adaptations to each in the repository. Each specifies a complete
palette and frame; none contains the adaptive-appearance instruction found
in the ten adaptive Angel identities. For this unrendered batch, selected
identity-appearance variants provisionally use each Sister's own palette and
frame, while explicitly source-preserving variants retain their source
policies. This is a documented interpretation, not evidence of an
edit-specific palette decision or visual acceptance. Exact target and home
collision checks preceded generation. All 180 Sister prompt pairs, configured
input names and character/family output prefixes were checked; selected inputs
exist in their configured home roots. No Sister workspace was changed. Do not
equate repository coverage with deployment, broader character coverage, source
equivalence or acceptance.

Male character inventory found 11 Angel identities and ten Bound identities.
Angelo's identity specifies fixed Prime appearance; the other ten male Angels
describe adaptive appearance. The Bound identities lack selected photos and
their workspace is planned, not active. Two collision-checked Angelo Edit
pilots now exist in the repository only: Background preserves source appearance
and physique, while Enhance Basic provisionally selects his identity
appearance and male frame. Neither selects a female figure detail or a
replacement outfit. Prompt pairs, configured input names and character/family
output prefixes were checked; a repeat workflow preview reports both unchanged.
Angelo's configured photo was absent from the resolved Angel Primes input root.
No input was staged and no male workflow was deployed or rendered. His Prime
identity note does not settle Edit-specific appearance policy.
The male frame resolves from `build`, `chest`, `arms`, `waist` and `legs`;
an earlier female-field-only inventory did not establish that it was missing.

After reviewing the ten adaptive identity notes and their complete individual
male frames, the same Background and Enhance Basic auditions were generated
for those ten in the repository. Background preserves source appearance and
physique. Enhance Basic selects each identity's frame while preserving source
hair, eye color and skin tone, matching their adaptive notes; it selects no
replacement outfit or female figure detail. Both source-preserving grounded
and relaxed pose auditions preserve source physique and clothing when present.
The other neutral or source-relative Background, Cleanup, Enhance, Full and
Deluxe variants were adapted for all 11 using each male frame without the
female figure detail. The source-color Plus variants explicitly retain their
selected two-piece swimsuit; Deluxe Reclining and Seated explicitly retain
their high-heeled shoes. These are selections for those auditions, not general
wardrobe defaults. A separately named Background Frame audition uses each
identity frame instead of the female Bust variant; it is not an equivalent
anatomical adaptation.

The resulting census is 18 repository-only auditions per male Angel:
17 counterparts to the current generic suite plus that Frame alternative,
198 unique assemblies and graphs total. All prompt pairs, configured input
names and character/family output prefixes were checked; repeat builds
previewed unchanged. A word-level check found no female-specific terms in
their positives; it is not a full semantic audit. Configured male Angel photos
were absent from the resolved input root. No input was staged and no male
workflow was deployed or rendered. Review the swimsuit and footwear choices,
Angelo's provisional Edit appearance interpretation, source fidelity and
visual results before treating these adaptations as accepted. Bound identities
still lack selected photos and their workspace is planned, not active.

One separately named ordered Prime audition now exists for each of the 11
female Angels, 11 male Angels and ten Sisters. These use the ordered Alpha
shell and each identity's individual frame rather than the older standard
figure profile. Angelica and Angelo select their fixed appearance; the other
Angels preserve source hair color, eye color and skin tone as their adaptive
notes specify, including concise source-preserving negatives rather than
identity-palette exclusions. Sister identity appearance is selected
provisionally, as in their Edit auditions. The female and Sister auditions use
source-inspired hair-down styling and neutral two-piece adaptations; the male
auditions select their identity hairstyle and a swim brief, except Angelo's
pastel trunks. These are explicit choices and not exact replacements for all
legacy underlayer, hairstyle, makeup or figure details.

All 32 prompt pairs, configured photo names, output prefixes and graph denoise
were checked, and repeat builds previewed unchanged. The 11 female Angel
graphs were installed additively and byte-verified in Angel Primes; male and
Sister graphs remain repository-only. The older Prime cards, prompts and
workspace workflows were not replaced. Male source photos are still absent;
all 32 auditions await source review and visual acceptance. This covers one
Prime audition per character, not every Alpha variant or a settled policy for
the Sisters' source-versus-palette behavior.

The saved Enhance Pose source includes eye-definition cues absent from its
audition. The generic, 11 Angel and ten Sister assemblies now select the
shared eye-definition piece; adaptive Angels use a composite that also keeps
their incoming-eye-color anchor. In-memory previews showed only one added or
changed Eyes line and identical negatives in all 22 prompts; repository
graphs changed only in the positive prompt widget. The 12 installed Female
and Angel graphs were prompt-patched with checked workspace backups; all other
graph settings were preserved. Backup IDs: Female `20261124-203037-094041`;
Angelica `20261124-203038-560281`, Azaline `20261124-203040-284820`,
Camaris `20261124-203042-035825`, Gavrielle `20261124-203043-767098`,
Haniya `20261124-203045-501027`, Nyxene `20261124-203047-216250`,
Ravaelle `20261124-203048-934150`, Remiah `20261124-203050-650724`,
Sammara `20261124-203052-378862`, Sandalyn `20261124-203054-103658`,
Seraphine `20261124-203055-811423`. The Sister graphs remain repository-only.
These changes do not establish rendered behavior or source equivalence.
Validation then rejected the cross-kind composite: `includes` only accepts
pieces of the same kind. The adaptive composite now extends the existing
reference eye-color piece and repeats the short photography-detail sentence;
a focused test compares it with the original detail to detect drift.
That correction changed only punctuation in the ten adaptive prompts.
Their graph updates were checked and prompt-patched with verified backups:
Azaline `20261124-203844-603961`, Camaris `20261124-203846-327077`,
Gavrielle `20261124-203848-061216`, Haniya `20261124-203849-810585`,
Nyxene `20261124-203851-520592`, Ravaelle `20261124-203853-220406`,
Remiah `20261124-203854-964589`, Sammara `20261124-203856-686612`,
Sandalyn `20261124-203858-400480`, Seraphine `20261124-203900-136582`.

The four hash-bound Deluxe sources explicitly retain existing jewelry; an
earlier interpretation incorrectly removed it. Their shared audition policy
now removes non-jewelry props and retains existing jewelry. An in-memory
comparison of all 88 consumer prompts found only the edit-task line changed
and negatives unchanged. All 88 repository graphs changed only their positive
prompt widgets. The 48 installed Female and Angel graphs were prompt-patched
with verified backups, preserving other settings. Backup IDs: Female
`20261124-203445-296895`; Angelica `20261124-203447-773492`, Azaline
`20261124-203450-573066`, Camaris `20261124-203453-365876`, Gavrielle
`20261124-203456-163976`, Haniya `20261124-203458-912642`, Nyxene
`20261124-203501-687983`, Ravaelle `20261124-203504-449623`, Remiah
`20261124-203507-241490`, Sammara `20261124-203509-984371`, Sandalyn
`20261124-203512-777209`, Seraphine `20261124-203515-509061`. The 40
Sister graphs remain repository-only. The adaptations still differ in pose,
camera and excluded source-specific directions; visual acceptance remains open.
The source Prime's pastel color-blocked swimsuit details are now represented by
a separate reusable studio outfit piece rather than the former plain version.
The generic Prime audition graph was prompt-patched with verified backup
`20261124-204232-975729`. The two generic A-pose auditions also now specify
that the head faces the camera squarely, as in their saved sources; both
installed graph patches were verified against backup
`20261124-204339-223699`. These updates changed only positive prompt widgets,
not inputs or other graph settings. No render or visual equivalence is claimed.
All nine saved Prime sources explicitly direct gaze to camera. The Alpha
reference shell now accepts an independently selected gaze, and the 12
source-inspired generic auditions select the existing camera-gaze piece.
The two source-preserving outfit auditions remain byte-identical. The 12
workspace prompt patches were checked against backup
`20261124-204617-261595`; only positive prompt widgets changed.
The hash-bound Outfit 34 source additionally specifies swept-back front hair
with brows and temples visible. Its three-quarter audition now selects a
reusable extension of the existing hair-down piece. The in-memory prompt
preview showed only that sentence added, with negative text unchanged. The
repository and Sovereign Females graphs were checked against their prior
versions; only the positive prompt changed. Workspace backup
`20261124-205708-710928` verified, and the repeat deploy preview was aligned.
The source's explicit torso angle was initially left as a review item in the
omissions ledger; the subsequent correction is recorded below. No visual
equivalence is claimed.
All nine saved Prime sources contain the same swept-front hair cue. The
other 11 source-inspired generic Prime and outfit auditions now select the
same extension; the two source-preserving outfit auditions were not changed.
In-memory previews showed just the added hair sentence with unchanged
negatives. All 11 repository and installed graphs were checked against
their prior versions; only the positive prompt changed. Workspace backup
`20261124-210051-423615` verified. These remain unrendered adaptations.
All nine saved Prime sources also request a wide pullback including the
surrounding scene and seamless extension. The 12 source-inspired auditions
now select a reusable framing extension for those cues, while the two
source-preserving outfit auditions remain unchanged. The in-memory previews
and repository/workspace comparisons showed only the new positive sentence,
with negatives, input selections and other graph settings unchanged.
Workspace backup `20261124-214000-997672` verified; visual equivalence remains
open, including the source's film-still wording.
All nine saved Prime sources also specify level, wide-open eyes. The 12
source-inspired generic auditions now select a separate reusable eye-detail
piece with those cues; the general eye-detail piece and two source-preserving
outfit auditions remain unchanged. In-memory previews showed only the
eye-detail sentence changed, with negatives unchanged. Repository and
Sovereign Females graph comparisons confirmed only that sentence changed in
the positive widget and its named mirror. Workspace backup
`20261124-220045-100143` verified all 12 files. No images were rendered;
source-by-source comparison and visual acceptance remain open.
The saved Outfit 34 source's upper-torso direction is now explicitly selected
in its three-quarter view. The source's incomplete overall turn is still
interpreted as 45 degrees. The in-memory preview and repository/workspace
comparisons showed only the torso sentence added in the positive widget and
its named mirror; negatives and other graph settings were unchanged.
Workspace backup `20261124-220415-710483` verified. The pose remains
unrendered and unaccepted.
The generic later-phase census found all 18 existing Studies, Layers,
Wardrobe, Scenes and Bench assemblies have current generated prompts and
matching installed workflow names. All 18 installed graphs still use the
intentional `reference/manual` namespace, and none of their configured
inputs was present in the resolved Sovereign Females input root. These
counts do not establish that the phases are render-ready or migrated to
the new output namespace; preserve the reference graphs until the
non-removing transition is selected.
Nine separately named Layers, Wardrobe, Scenes and Bench routing auditions
now complement the nine Studies auditions. The nine retain byte-identical
rendered prompts, the existing repository input names and graph denoise
settings, while using the Sovereign Females output namespace. Their graphs
were installed with `--mode new`, byte-verified and left existing on repeat
preview; the protected reference workflows were not replaced. This provides
an additive namespace alternative, not a phase-structure audit or render
readiness. Configured inputs remain absent.

The later-phase audit found additional denoise disagreements: the two
Wardrobe and two Scene cards say `~0.5-0.7` while their legacy prompt headers
and graphs use `~0.8-0.9` and `0.9`; three Bench motion cards say `~0.4-0.6`
while headers and graphs use `~0.85-0.95` and `0.95`. The two Layers cards
and headers say `~1.0`, but the configured golden-input rule selects `0.9` in
their graphs. The new routing auditions intentionally preserve these existing
graph choices. No range is visually accepted; consider a separately scoped
opt-in comparison rather than silently changing the shared templates or
reference graphs.

Two additional Layers preservation auditions now apply a selected studio
one-piece or two-piece outfit while retaining the incoming person's pose,
appearance, setting and lighting. They use a separate ordered template and
concise negatives, rather than the legacy A-pose construction template.
Both were built with an explicit configured Prime filename as a provisional
input, not the legacy default Bare role; their graph denoise is `0.7`.
Their prompt pairs, input names, output prefixes and installed bytes were
checked, and repeat previews reported two unchanged/kept. Recreating these
graphs no longer requires `--input`: exact per-workflow role overrides select
Prime for both Qwen auditions and their FireRed counterparts. Creation
previews, choice grouping, isolated reset and denoise planning were tested;
other Layers workflows retain the legacy role. No live reset was performed.
Input selection and availability for the
resolved workspace remain separate from this configuration, as do rendering
and visual acceptance. Legacy Layers and reference graphs remain unchanged.

That comparison is now available as seven separately named auditions:
two Wardrobe and two Scene graphs select `0.7`, while three Bench graphs select
`0.6`, the high end of each assembly's range. Their rendered prompt bodies and
negatives match their routing counterparts; input names and Sovereign Females
output prefixes were checked. All seven were installed additively and
byte-verified. Existing routing and reference graphs were not replaced.
The five shared templates retain their historical defaults via an opt-in
`denoise_hint`, and all 2,272 existing non-opted-in consumer renderings were
compared against their former literal headers with byte-identical results.
Neither range has been visually accepted and configured inputs remain absent.

The generic back and profile Studies prompts also directed camera-facing eyes
and expression despite requiring the head to face away or into profile. Two
separately named visibility auditions use a shared directional-view template,
retain identity and incoming clothing, and do not require a frontal gaze or
expression. Their prompt pairs, existing input selections, `0.7` denoise and
output prefixes were checked; both graphs were installed additively and
byte-verified. They do not replace the original or denoise-only auditions.
Their configured input is absent and visual acceptance remains open.

The generic profile-head prompt has the same direction conflict. A separate
profile-head visibility audition preserves the incoming expression instead of
requiring both eyes and camera engagement. Its generated and installed graph
bytes, prompt pair, configured A-pose filename, `0.6` denoise and output
prefix were verified; repeat previews were unchanged/kept. Input availability
and visual acceptance remain open, and the legacy head graphs are untouched.

Four further auditions cover the three-quarter body view, three-quarter head,
face close-up and standard front head using the directional templates. They
keep the incoming expression rather than selecting the legacy replacement
smile; the front and three-quarter head views still direct gaze toward the
camera. The body selects the existing Bare role and `0.7` denoise; the heads
select the A-pose role and `0.6`. Their installed bytes, prompt pairs, input
names and prefixes were verified, with repeat previews unchanged/kept. They
do not replace reference bindings or establish input availability or visual
acceptance.

Separate high-bun and beach-wave preservation auditions select their existing
hairstyles while preserving the incoming setting, pose, face and outfit.
They use concise negatives and per-workflow Prime-role overrides rather than
the legacy Bare role; the wave piece retains its light-breeze cue. Both
generated and installed graphs, prompt pairs, configured Prime filenames,
`0.6` denoise and output prefixes were verified, with repeat previews
unchanged/kept. Input availability and visual acceptance remain open; the
legacy hairstyle graphs are untouched.

Two source-photo Wardrobe replacement auditions address the original
underlayer/bleed-through problem without changing the legacy templates. They
select the existing half-plate and evening-gown pieces, request a full-figure
A-pose and studio backdrop, replace previous garments and background, and
preserve identity. The armor selection resolves the legacy bare-arm versus
armored-sleeve conflict and does not request a visible back from the front.
Both use exact photo-role overrides and provisional `0.7` denoise. Installed
bytes, prompt pairs, configured photo filenames and output prefixes were
verified; repeat previews were unchanged/kept. The photo is not staged in
the resolved workspace, and whether the replacement succeeds needs a render
and human review.

Two additional source-photo Scene auditions select the existing Glamour and
Signature compositions while explicitly replacing the prior outfit and
setting. An opt-in eye-glow piece avoids malformed generic source-color
substitution without changing the shared legacy default. Both use `photo`
overrides and provisional `0.7` denoise. Installed bytes, prompt pairs,
configured photo filenames and output prefixes were verified; repeat
previews were unchanged/kept. Input staging and visual acceptance remain
separate gates.

Three additional Bench motion auditions apply catwalk, hand-on-hip or twirl
motion while retaining the incoming identity, outfit and setting. They use a
separate preservation template and exact Prime-role overrides, with `0.6`
denoise. Installed bytes, prompt pairs, configured Prime filename and output
prefixes were verified; repeat make and patch previews found all three
unchanged/aligned. The twirl uses a separate motion piece that only describes
loose fabric if present, rather than assuming a skirt or drape. Its installed
prompt correction was backed up and checked under workspace receipt
`20261125-001744-075769`; comparison with that backup confirmed only the two
intended prompt changes. Configured input availability, rendering and human
acceptance remain separate gates; legacy Bench workflows remain untouched.
The combined generator, Deluxe-reference and workflow suites passed 214
tests after the correction; the routine repository check passed.

Five source-inspired independent hand-detail pieces and a separate
blowing-kiss gesture now use an optional `gesture` slot in the ordered Edit
and Alpha templates. The five note mappings separate hand styling from
posture, manicure and props. A separate generic Silk audition selects the
kiss gesture and a compatible pursed-lip expression rather than the
existing smile; the original Silk alternatives remain unchanged. The new
graph uses the configured photo filename and `1.0` denoise. Its installed
bytes, prompt pair, input name and prefix were verified; repeat previews
reported one unchanged/kept. The configured photo still requires staging in
the resolved workspace, and visual acceptance remains open. All 645 existing
non-opting-in Edit and Alpha assembly renderings matched their former
templates byte-for-byte in an in-memory comparison; focused gesture fixtures
and the routine check passed.

A separate generic Gown replacement audition requests replacement of the
prior garment design while reusing its colors and fabric when present. Its
existing color-only and fabric-and-color adaptation workflows remain
unchanged. The new graph was installed additively with the configured photo
filename and `1.0` denoise; its bytes, prompt pair, input name and output
prefix were verified, with repeat previews unchanged/kept. This is an
unrendered comparison, not proof that source-garment bleed is eliminated.

Six saved Edit sources select a wide environmental film-still pullback:
Background Enhance, Cleanup Enhance, Enhance Basic, Enhance Plus, Enhance
Pose and Full. Separate reusable framing pieces now add that cue while
retaining either the incoming pose or the selected replacement pose.
The six generic assemblies and the corresponding 192 named assemblies were
previewed in memory: each generated prompt changed only its camera line.
All six generic graphs and all 192 named repository graphs were regenerated.
Six generic graphs were patched in Sovereign Females with verified backup
`20261125-003909-647613`. The 66 female-Angel graphs were patched in Angel
Primes with one verified workspace-local backup per character:
Angelica `20261125-004238-118746`, Azaline `20261125-004251-404355`,
Camaris `20261125-004254-396039`, Gavrielle `20261125-004257-352381`,
Haniya `20261125-004300-172052`, Nyxene `20261125-004303-091259`,
Ravaelle `20261125-004305-934441`, Remiah `20261125-004308-965773`,
Sammara `20261125-004311-803401`, Sandalyn `20261125-004314-887014`,
and Seraphine `20261125-004317-718283`. All 72 installed graphs were checked
against their repository prompts and backup versions; only the intended
camera text changed. Repeat make previews reported the 198 graphs unchanged,
and per-Angel and generic patch previews reported them aligned. The 66 male
Angel and 60 Sister graphs remain repository-only; no other workspace was
changed. Inputs, rendering and human acceptance remain separate gates.

Saved Enhance Basic, Enhance Plus and Full specify wide-open eyes. A separate
reusable eye detail carries that cue without the level-eye instruction from
Alpha; all 99 corresponding generic and named Edit assemblies now select
it. In-memory previews and regenerated prompts differed only in that eye
sentence. All 99 repository graphs were checked against generated prompt
pairs, configured photo filenames and prefixes. The three generic and 33
female-Angel graph patches were verified against 12 workspace-local backup
receipts; exact backup comparisons found only the intended eye wording
changed. Receipts: Female `20261125-005329-273837`; Angelica
`20261125-005322-151394`, Azaline `20261125-005324-526989`,
Camaris `20261125-005327-193294`, Gavrielle `20261125-005331-397678`,
Haniya `20261125-005333-918887`, Nyxene `20261125-005336-396086`,
Ravaelle `20261125-005338-864205`, Remiah `20261125-005341-230004`,
Sammara `20261125-005343-784310`, Sandalyn `20261125-005346-230441`,
and Seraphine `20261125-005348-750847`. Repeat make previews reported 99
unchanged and workspace patch previews found all 36 aligned. A broader
initial make preview also matched the protected legacy Female Enhance Basic
prompt; it was not applied. The final exact-stem selection excluded it.
Male and Sister graphs remain repository-only; expression preservation and
visual acceptance still require review.

The four saved Deluxe sources also request a high-angle environmental film
still. Their four source-inspired generic auditions now select an opt-in
high-angle film-still framing piece. Prompt previews showed only the new
camera sentence; installed graphs and prompt pairs matched the repository,
and workspace backup `20261125-005822-574241` verified four copies. Comparing
those copies with installed graphs confirmed only the intended camera text
changed. Repeat previews found four unchanged/aligned; rendering and human
acceptance remain open.

All nine saved Prime sources call for film-still framing. Fourteen generic
source-inspired Prime and outfit auditions now select an opt-in framing
extension that retains the existing full-figure and seamless environment
directions. In-memory previews showed only the new camera sentence; the
14 installed graphs, prompt pairs, configured photo and prefixes matched the
repository. Workspace backup `20261125-010502-624431` verified all 14 copies
and their camera-only deltas. Repeat previews found 14 unchanged/aligned.
The two source-preserving outfit auditions and legacy bindings remain
unchanged. This is not a render or visual-equivalence finding.

The same framing extension is selected by the 32 separately named ordered
Prime auditions (22 Angels and ten Sisters), without changing their identity
or eye-color policies. Their in-memory previews differed only by that
camera sentence; all 32 repository graph prompt pairs and output prefixes
were checked, and repeat make preview found 32 unchanged. The 11 installed
female-Angel graph patches and their camera-only backup deltas were checked;
repeat deployment previews found all 11 aligned. Male and Sister workflows
remain repository-only. The Angel Primes backup receipts, in character order
Angelica, Azaline, Camaris, Gavrielle, Haniya, Nyxene, Ravaelle, Remiah,
Sammara, Sandalyn and Seraphine, are:
`20261125-011459-560334`, `20261125-011500-843120`,
`20261125-011502-149021`, `20261125-011503-432602`,
`20261125-011504-712011`, `20261125-011506-025358`,
`20261125-011507-270553`, `20261125-011508-499922`,
`20261125-011509-768432`, `20261125-011511-118201` and
`20261125-011512-404245`. All 11 backup checks passed. Input availability
and visual acceptance remain separate.

The same 32 ordered Prime auditions now select level, wide-open eye detail,
matching the saved Prime cue. A separate source-color-preserving variant
keeps adaptive identities' incoming eye color; fixed-identity selections
continue using their identity colors. In-memory previews showed only the
eye-detail sentence changing. All 32 repository graph prompt pairs and
prefixes matched; 11 installed female-Angel graphs matched and differed from
their backups only in that sentence. Repeat previews found 32 unchanged and
11 aligned. The 11 Angel Primes backup receipts in the same character order
are `20261125-011920-406241`, `20261125-011921-749669`,
`20261125-011923-041831`, `20261125-011924-368837`,
`20261125-011925-684045`, `20261125-011927-050145`,
`20261125-011928-384723`, `20261125-011929-715517`,
`20261125-011931-013836`, `20261125-011932-392945` and
`20261125-011933-713591`; all checks passed. Male and Sister workflows remain
repository-only; eye appearance and expression require visual review.

Two additive generic Alpha footwear auditions now use a selected Prime
instead of the legacy Bare input. Their template preserves the person, outfit,
setting and pose apart from a necessary foot adjustment. The barefoot and
simple-heel selections use distinct outputs and explicit Prime role overrides;
the latter is not the legacy matching open-toed design. Both repository and
installed graph prompt pairs, configured Prime filename, `0.7` denoise and
output prefixes were verified. Repeat previews found two unchanged/kept.
The configured Prime is absent from the resolved workspace input directory;
no input was staged or image rendered. Focused generator and routing tests
passed. The existing Bare-input footwear workflows remain intact.

The four additional high-angle Deluxe variants now also have named auditions
for all 22 Angels and ten Sisters: 128 distinct cards, prompts and repository
graphs. Each retains its character's existing frame and family appearance
policy; none selects an outfit. Relaxed-edge and seated-edge select simple
heels, including in the male auditions; side-propped and resting-propped do
not. Their denoise follows the corresponding generic audition: `0.9` for
relaxed and resting, `1.0` for side and seated. Prompt pairs, configured
photo names, denoise and output prefixes were verified for all 128 graphs.
The 44 female-Angel workflows were installed additively and verified against
the repository; repeat previews found all 128 graphs unchanged and all 44
installed workflows kept. All 11 configured female-Angel photos exist in the
resolved Angel Primes input root; that is not image or identity acceptance.
The 44 male-Angel and 40 Sister workflows remain repository-only. Other input
availability, male footwear choices, source comparison and visual acceptance
remain open. No legacy workflow was replaced. The combined generator, Deluxe
and workflow suites passed 226 tests after this batch.

The four newer generic and 128 named Deluxe auditions now select the saved
Edit sources' flat, soft frontal key rather than gentle fill. In-memory
prompt comparisons found only the lighting sentence and removal of the old
light component's two negative terms changed. All 132 repository graphs
matched their prompts, inputs, denoise and prefixes; make preview found all
unchanged. The four generic and 44 female-Angel workspace graphs were patched
with backups; each installed graph matched the repository and differed from
its backup only by that transformation. All 12 backup checks passed and
repeat per-hero deployment previews found four aligned each. Receipts:
Female `20261125-013901-433579`; Angelica `20261125-013902-782966`;
Azaline `20261125-013904-557289`; Camaris `20261125-013906-517332`;
Gavrielle `20261125-013908-314167`; Haniya `20261125-013910-061223`;
Nyxene `20261125-013911-771312`; Ravaelle `20261125-013913-457636`;
Remiah `20261125-013915-185682`; Sammara `20261125-013916-979329`;
Sandalyn `20261125-013918-659234`; Seraphine `20261125-013920-475601`.
Male and Sister graphs remain repository-only; lighting and all results still
require visual acceptance.

The original four generic Deluxe auditions and their 128 named counterparts
now use the same source-inspired flat key, while retaining their distinct
poses and camera choices. An in-memory comparison of all 132 prompts found
only the lighting sentence and removal of the prior light's two negative
terms changed. All 132 repository graphs matched prompt pairs, configured
inputs, denoise and prefixes; repeat make preview found them unchanged.
The four generic and 44 female-Angel installed graphs matched their repository
graphs and differed from their backups only by that change; all 12 backup
checks passed and repeat deployment previews found four aligned per hero.
Receipts: Female `20261125-020426-636798`; Angelica `20261125-020427-877495`;
Azaline `20261125-020429-445663`; Camaris `20261125-020431-153649`;
Gavrielle `20261125-020432-885103`; Haniya `20261125-020434-717208`;
Nyxene `20261125-020436-614499`; Ravaelle `20261125-020438-392095`;
Remiah `20261125-020440-193295`; Sammara `20261125-020441-839167`;
Sandalyn `20261125-020443-453466`; Seraphine `20261125-020444-995696`.
The 44 male-Angel and 40 Sister graphs remain repository-only; source
comparison and visual acceptance remain open.

The Studies hairstyle-preservation template header no longer assumes an
A-pose while the prompt asks to preserve the incoming pose. In-memory
comparison of both generic hairstyle outputs found only that header changed;
their positive and negative model prompts remain identical. After regenerating
those two files, the repository make preview found two unchanged and the
installed graph, prompt pair, prefix and configured input matched for each;
the deployment preview found two aligned. Both still select the configured
Prime and require input and visual review; no workspace patch was needed.

The two source-photo Wardrobe replacement auditions now select view,
background and lighting independently. They use a reusable A-pose extension
that retains empty hands, a separate light-grey backdrop and neutral frontal
lighting. The chosen view explicitly adds a level head, square shoulders and
pose replacement; selected view/background negatives add seated pose, cropped
feet, colored backdrop and busy background. This is a deliberate prompt
change, not byte-identical behavior or proof of a render. An alternate
view/background/light fixture confirms independent substitution and removes
the old selected negatives. In-memory previews and installed-versus-backup
comparisons found only those prompt changes. Both workspace patches matched
their repository graphs; backup `20261125-015354-880021` passed its check,
and repeat make/deploy previews found two unchanged/aligned. Configured
photo availability and visual acceptance remain separate gates.

The source-photo Scene replacement shell now accepts optional independent
lighting and its negatives. Both existing cards omit that selection and
rendered byte-identically in memory; their installed graphs, prompt pairs,
prefixes and configured inputs remained aligned, with repeat previews
unchanged. A focused fixture exercised light replacement and its negative
slot. Both selected backgrounds already describe their light, so future
selections need compatibility review; no light or workspace patch was
applied to these existing auditions.

Seven hash-verified saved Prime outfit sources specify slender heels. Their
12 covered or source-outfit generic auditions now select a reusable
stiletto-heel extension that does not impose a shoe color or bare legs; the
source A-pose outfit, which does not select that heel shape, remains
unchanged. In-memory previews showed only the footwear sentence changing.
All 12 repository and installed graphs matched their generated prompt pairs,
input names, denoise and prefixes; installed-versus-backup comparisons found
only that sentence changed. Workspace backup `20261125-021213-572770`
passed its check, and repeat make/deploy previews found all 12
unchanged/aligned. This approximates heel shape rather than proving shoe
design or visual equivalence; the source's conflicting footwear negatives
remain intentionally excluded from these heel-selecting auditions.

A read-only end-to-end census checked all 22 current generic Edit cards and
19 generic ordered Alpha/Prime-input footwear cards: each installed graph
matched its repository graph, generated prompt pair, configured input name
and output prefix. Their graph denoise values were twelve at `0.9`, one at
`0.95`, 26 at `1.0` and two at `0.7`. This census excludes legacy and other
Alpha families; it does not prove that inputs are staged, render quality,
source-clause completeness or human acceptance.

A broader read-only census covered all 107 current generic Female cards.
Eighty-four installed graphs match their repository graphs; the other 23 are
legacy graphs intentionally preserved in place. Their prompt pairs and
denoise match the repository. Twenty-two differ only in output prefix;
`Female_Qwen_Alpha_2_Bare_Figure.json` additionally differs in its input,
seed and editor viewport. Do not blanket-patch these differences. This census
is card-based and does not include retained reference graphs whose old cards
have moved to new outputs; it does not establish source or visual acceptance.
An independent in-memory regeneration matched all 107 generic assembly cards
to their current prompt files: 22 Edit, 24 Alpha, 27 Studies, six Layers, eight
Wardrobe, eight Scenes and 12 Bench. This makes no writes and checks prompt
currency, not source-semantic coverage or render acceptance.

Before the subsequent named Prime framing rollout,
`bin\validate.cmd --scope workflow --check` passed all 454 selected tests.
After the framing rollout, the four focused named Prime identity/framing
tests and `bin\check.cmd` passed. The same four tests passed after the later
eye-detail selection. The earlier workflow-scope run found a reference
protection test fixed to the former 18-card count; it now verifies distinct
outputs for every active Edit card and disjointness from bound reference
prompts rather than rejecting new safe auditions. These fixture tests do not
establish source equivalence, input availability or human acceptance.

The supplied anatomy notes also led to opt-in high-angle framing, lighting,
gaze, hair and figure selections. They do not change existing character
identities. The high-angle camera is selected by the four new Deluxe
alternatives described above, not the earlier auditions whose pose pieces
contain camera directions. The
[omissions inventory](../../../art/prompt-migration-omissions.md#anatomy-note-decomposition-inventory)
now has entry-level mappings and exclusions, but remaining unmapped details,
integration and visual review are still open.

The nine generic Studies cards have a separate denoise mismatch: their body
cards specify `~0.5-0.7` but the shared template headers say `~0.8-0.9`
and their installed graphs use `0.9`; hair and head cards specify
`~0.4-0.6`, while headers say `~0.7-0.8` and installed graphs use `0.8`.
The workflow generator reads the header, not the card, when creating a
graph. Those three shared templates have 993 total assembly consumers, so
do not assume either value is visually validated. They now expose an opt-in
`denoise_hint` token while defaulting to their historical headers. All 993
existing assembly renderings were compared byte-for-byte against the former
literal templates and remained unchanged. Nine separately named generic
Studies auditions opt into their card ranges: their graphs expose `0.7` for
body and `0.6` for hair and head, and their prompt bodies and negatives match
the corresponding existing prompts. All nine were installed with `--mode new`
and verified byte-for-byte; the old `reference/manual` graphs were not
replaced. The inputs remain absent and neither range is visually accepted.
No shared default or existing graph setting was changed.
The opt-in accepts only supported Studies templates and parseable ordered
denoise ranges between 0 and 1; invalid values fail generation. The art-card
schema constrains the opt-in spelling. The isolated mutation smoke passed
19/19 after the schema change.
Enhance Basic was likewise extended additively to the ten adaptive Angels.
It uses each character's frame and a neutral figure detail while preserving
source hair, eyes, skin and facial likeness; it continues incoming clothing
when present as the camera extends the view. Each selected photo existed and
the exact card, prompt and workflow targets were vacant. The ten graph
creations and `--mode new` installs were previewed, and installed bytes,
prompt pairs, photos and output prefixes verified. With Angelica's
identity-appearance version, this provides Enhance Basic for all 11 female
Angels; it does not establish visual acceptance.
The generator, workflow and reference-execution suite then passed 211 tests;
`bin\check.cmd` also passed.
An Angelica grounded three-quarter pose audition was also installed. Unlike
Enhance, it explicitly preserves the source physique, hair, face and any
incoming clothing, without selecting or adding a replacement outfit. A
follow-up correction removed a duplicate face policy and added a reusable
conditional clothing-preservation policy; both workspace updates were backed
up and receipts `20261124-182907-511509` and `20261124-183048-901294`
verified. Its installed bytes, input, output prefix and preservation wording
were checked; no render or visual acceptance is claimed.
The same source-preserving grounded pose audition was extended additively to
the other ten female Angels. Each selects its own configured photo and output
namespace but preserves the incoming physique, hair, face and clothing rather
than imposing a shared physique or character palette. Targets were checked
for collisions, and exact creation and `--mode new` deployment were previewed.
All ten installed bytes, prompt pairs, photo selections and output prefixes
were verified. Together with Angelica, this provides that one pose for all
11; other poses and Edit families remain open and none were visually accepted.
The two generic pose auditions now also preserve incoming clothing and
accessories if present, rather than leaving the outfit unspecified. Their
duplicate face-preservation sentence was removed. The shared policy now
allows existing clothing to continue into newly visible areas without
selecting a replacement outfit; it no longer uses the ambiguous `added
clothing` negative. The two generic and one Angelica graph patches preserved
their other settings, inputs and output prefixes; receipts
`20261124-191547-839126` and `20261124-191547-803553` were verified.
After these Background, Enhance, pose and Alpha updates, the focused
generator, workflow and reference-execution suite passed 210 tests and
`bin\check.cmd` passed.
The focused generator and workflow suites passed 174 tests; 309 workflow
subsystem tests also passed directly after isolating their test fixture from
the new production namespace. `bin\check.cmd` passed. The supported
workflow-scope validator initially failed because `test_machine_tuning.py`
was missing from the launcher inventory. It is now registered, its five
tests pass, and `bin\validate.cmd --scope workflow --check` passes.
The ordered Edit shell now deduplicates identical selected component-negative
phrases in template order without changing positive anchors. In-memory
comparison retained the positives and negative-term sets for all 18 generic
Edit prompts; eight required updates. The Angelica pose pilot also changed.
All nine were updated with workspace-local backups; receipts
`20261124-184051-760703` (eight Female) and `20261124-184053-404286`
(one Angelica) were verified, as were installed bytes, prompt pairs and output
prefixes. No images were rendered. Exact term checks are not a semantic
negative or source-fidelity audit.
The same bounded deduplication now applies to the Alpha reference shell.
In-memory comparison preserved positive text and ordered negative concepts
across all 11 generic Prime/outfit reference assemblies; four changed. Those
four installed graphs, prompt pairs, input names and output prefixes were
verified; Sovereign Females backup receipt `20261124-184348-256455` covers
the updates. Static negatives and other shells are not deduplicated, and
source fidelity and visual acceptance remain open.
All nine saved Prime sources specify natural makeup and lips. The eight
source-inspired outfit variants now select a reusable soft-natural makeup
piece; the two older source-preserving auditions remain unchanged. The
in-memory comparison found only the added makeup line, and the eight updated
installed graphs, prompt pairs, input names and output prefixes were verified.
Sovereign Females backup receipt `20261124-184632-594147` covers the updates.
The source-inspired Prime and eight outfits also select a reusable hair-down
reference that retains incoming length and texture and places longer hair
forward. This favors the explicit hair-down direction where the sources also
say to retain the incoming style. Generic hair color remains source-relative
even where the saved source selected a fixed color. The hair update did not
change the two source-preserving outfit auditions. Nine installed graphs,
prompt pairs, input names and output prefixes were verified; backup receipt
`20261124-184934-661968` covers the update.
The two source-preserving outfit auditions formerly selected a default
replacement smile while also requiring the original expression. They now
select a reusable source-expression policy instead; the unrelated smile
negatives were removed. Both installed prompts, graphs, input names and output
prefixes were verified, with backup receipt `20261124-185350-560584`.
The source-specific Outfit 34, Gown, Halter and Silk pose directions were
compared with their seven outfit auditions. Four reusable view pieces now
retain their distinct heel, gesture and stride cues; the Silk blowing-kiss
gesture is deferred because it conflicts with the selected smile. The
[omissions ledger](../../../art/prompt-migration-omissions.md#known-differences-alpha-prime)
records the adaptation and the incomplete source direction. Seven installed
graphs were checked against their original backups: only the positive Pose
line differs, and the negative prompts, input choices and output prefixes
remain unchanged. Backup receipts `20261124-185707-721796` and
`20261124-185914-556129` were verified; the latter covers a follow-up that
restored the gown's existing negative. Generator and affected workflow
suites passed 206 tests, followed by 65 generator tests after that correction.
No render or visual acceptance is claimed.
The shared saved Prime negative block also contains an `extra clothing`
guard absent from the gown, halter and silk transformations. Six
source-color/source-fabric variants now select that one concise guard.
Composed pieces declare it directly because `includes` joins descriptions,
not the included pieces' negatives. Six installed graphs were checked
against their backups: only that negative term was added; positives, input
choices and output prefixes were unchanged. Backup receipt
`20261124-190511-885746` was verified. The rest of the semantic negative
comparison remains open.
Before scaling, select per-family preservation/change
policies, review character figure wording and conflicts, validate distinct
hero paths and photo bindings, and keep existing character and reference
jobs intact. The older scaffolder contains retirement operations and is not
a safe blanket migration command.

The saved Celestial sources share metallic design cues but contain excluded
directions. A separately named covered-metallic outfit audition now adapts
the first source's stepping stance, polished finish, source colors and
heels. Its covered fabric is an intentional new alternative, not a faithful
replacement for either source. It was generated and installed additively in
Sovereign Females; its graph bytes, prompt pair and output prefix were
verified. The configured generic input is still absent. The
[omissions ledger](../../../art/prompt-migration-omissions.md#known-differences-alpha-prime)
retains the unresolved source and visual reviews.

The second Celestial source's distinct hand-on-hip, hair-touch and
raised-heel pose is now available as a separate covered-metallic audition.
It reuses the same covered wardrobe alternative and is not an equivalent
for the source. It was generated and installed additively; its graph bytes,
prompt pair and output prefix were verified. The generic input remains
absent and visual review remains open.

The saved Pushup source also has a separately named neutral silk-crouch
audition, retaining the crouch, hand placements, source colors and heels
while excluding its source-specific anatomical and removal directions. It
was installed additively in Sovereign Females; its graph bytes, prompt pair
and output prefix were verified. The generic input is still absent. This is
an adaptation for review, not an equivalent or visual acceptance.

**Status:** WF1 planning plus WFC1, WFB1 and the active WFE2 family batches
in the execution spine. The supported adaptations described below are
fixture-tested; source review and visual acceptance remain open. Preserve all existing
pieces, sets, variants and generated coverage. Do not remove, retire or drop experiments in this
round; later cleanup requires its own inventory, review and authorization.
The user selected replacement of the current Cleanup Basic *behavior* after
review, not removal of other recipes. Proposed path changes must preserve
existing coverage and consumers until a separately approved transition.

The local manual workspace was inspected read-only: 17 `0_Edit` files without
`Bare` in the filename across Background (5), Cleanup (3), Deluxe (4),
Enhance (4) and Full (1), plus nine `1_Prime` files. This is a preliminary
comparison, not the completed P14 ledger. The user designates the saved
ComfyUI workflows as the go-to source: existing repository workflows must be
adapted or their behavior replaced to align with these newer versions.
Earlier repository pilots are prior art, not the source of truth. `1_Alpha`
had not yet been revised when first supplied; later user revisions supersede
this preliminary observation. The complete source set is not frozen, and
graph behavior and visual results are not validated. Preserve the originals;
identify and hash each selected source before its migration. Never put private
source paths or embedded metadata into tracked files.

### Intended flow and source findings

- `0_Edit` is optional source preparation and experimentation; independent
  variants can clean a photo or a chosen generated image. Direct source to
  `1_Prime` remains preferred when it works. Keep source appearance and outfit
  unless a selected workflow explicitly changes an attribute; select those
  changes individually, not a blanket hero override.
- The user wants outfit auditions under `1_Prime`: preserve/adapt the incoming
  outfit or select a different clothed outfit to evaluate a person early.
  `2_Studies` explores selected results before complex later workflows.
  Consider moving Bench capabilities into these phases, but inventory and
  review each role first: the current Bench is `motion` on any phase's image,
  while Studies already has body, head and hair. Which Bench variants belong
  in Prime, Studies or remain cross-phase is open; do not move or remove
  existing cards or generated workflows in this round.
- The three Cleanup sources retain scenery and jewelry, clean objects and
  overlays, and specify neutral studio lighting. Basic explicitly retains
  the outfit; Cleanup does not explicitly say it is the existing outfit;
  Cleanup Enhance also expands framing and alters clothing. All three expose
  denoise 0.9 and request a slight skin-tone change; hair/eye changes are not
  specified. The user chose hands-free cleanup with overall pose preserved,
  allowing hands to adapt when objects are removed. Cleanup should select a
  JSON piece for the slight skin-tone change in the workflows; other pieces
  can preserve the original or select a stronger change. The intended benefit
  is more consistent tone, including fewer tan lines; that is not yet a
  measured or visually accepted result.
- Background sources select a grey backdrop and remove jewelry, unlike Cleanup.
  Enhance sources select hair/eye/skin appearance changes and full-figure
  framing; the older conservative Enhance piece is not equivalent. Full
  retains the source background while expanding framing; its former pilot
  selected grey. Compare each variant, not just its family label.
- Prime sources mix poses, outfit choices and appearance instructions. One
  requests an A-pose and also the exact original pose; resolve that conflict
  instead of combining both. Their currently exposed denoise is 1.0; this is
  a source observation, not a validated setting or an image-quality result.

### Proposed reusable assembly

P14/P15/P21 compare each selected source's supported non-explicit sections,
order, settings, preserve/change intent and negative prompt against current
art data. P16 implements only a reviewed, selected slice. A small number of
templates is preferred: assess one shared ordered shell for the supported
`0_Edit` families and shared components across Prime and Studies; do not
assume all families have identical order or that one shell already works.

| Concern | Existing starting point | Mapping/change to review |
| --- | --- | --- |
| Assembly and sequence | `components.<slot>` produces a named prompt token; optional template lines already exist | Select reusable JSON pieces in each set; preserve source order and intentional repetition. Separate optional camera, edit and result sections where needed. JSON tags are not prompt substitutions, although edit-family tags currently affect routing. |
| Environment | `backgrounds/studio/grey-even.json` and `edits/policies/background-preserve.json` | Both currently couple backdrop and lighting. Reuse their applicable wording without blindly changing shared consumers; select background and lighting independently where required. Cleanup defaults to neutral studio light. |
| Pose and framing | `edits/policies/pose-preserve.json`, `framing-preserve.json`, `framing-full-length.json`, `studio/views/body` | Current pose preservation fixes hand positions; cleanup needs hands adaptable for object removal. Select full-frame expansion only where requested and reconcile negative prompts with framing. |
| Cleanup and clothing | `edits/cleanup/basic.json`, `edits/policies/clothing-preserve.json`, existing wardrobe pieces | Cleanup keeps jewelry while removing other accessories; Background sources differ. Separate preserve, adapt and selected-outfit replacement policies so source garments or accessories do not bleed through. Retain the requested outfit and explicit exceptions; do not merely layer a new outfit over the source. |
| Identity and appearance | hero art data, generic identity data, `FACE_POLICY`, `HAIR_POLICY`, `KEY_BLOCK`, `FIGURE` | Set per-attribute source-versus-hero behavior from each workflow. Generic sets can explicitly select same-as-source; hero data is used for selected overrides, not automatically for every attribute. Audit how promoted key details suppress figure repetition and how nested tokens resolve. |
| Prime and Studies | `prime-outfit-reference-human.txt`, `pose-female-human.txt`, `2_Studies` body/head/hair and Bench motion cards | Reuse applicable pieces; the current Prime outfit policy preserves the outfit, and the general Prime template has other stage consumers. Map outfit auditions and Bench roles before changing shared templates or routing. |
| Negative prompts and settings | piece `negatives` and per-set denoise | Review negatives together with each positive component, target outfit and camera choice. Preserve per-variant settings in the source ledger; do not infer render quality from values. |

For general sets, explicit JSON pieces can say to preserve source attributes;
for a character, the set selects hero data only for attributes that workflow
actually changes. Lighting, background, accessories and clothing choices
remain data-driven, not baked into each template. Check existing vocabulary,
schema and consumers before extending them; add missing pieces only when no
appropriate piece can be safely reused. Do not hard-code a particular
person's example values in general pieces.

### Nov 24 integrated vocabulary and workspace direction

The user wants one integrated pipeline: reuse existing names and data across
stages where the meanings match, vary the selected JSON by purpose, and
discuss duplication before consolidating it. P15 owns the cross-stage map,
including the newly implemented Cleanup slice; P14/P21 retain source intent
and order. Do not equate similar names without checking their values,
precedence and negative tokens:

| Observed overlap | Evidence and review boundary |
| --- | --- |
| `CLOTHING`, `CLOTHING_POLICY`, `WEARING` | The user selects `WEARING` consistently across stages; the referenced JSON chooses preservation, adaptation or replacement. The 14 current Edit/Prime reference assemblies and their three templates now use `WEARING` without changing their selected pieces, result repetition or rendered prompts. A compatibility fallback resolves either old slot when no `wearing` is selected; conflicting legacy slots fail explicitly. Existing wardrobe/scene templates already use it. Alpha `UNDERLAYER` and experimental base slots have separate defaults, layout, scaffold and animation consumers; map and preserve their behavior before a further transition. |
| `BODY`, `FIGURE`, `BODY_POLICY` | Cleanup uses `BODY` for a figure description; Bench uses `BODY` for the motion's torso/stance, while `FIGURE` comes from identity data. They are not automatically equivalent. Reusing `FIGURE` can override identity-derived text and must be checked with key-detail suppression and `FIGURE_NEG`. |
| `SKIN_EDIT`, `SKIN`, `SKIN_LINE` | Cleanup requests a source-relative change; existing skin tokens can come from the hero and key-detail machinery. Map source-relative versus identity values and negatives before selecting a shared slot. |
| `VIEW`, `POSE` | Cleanup and reference pilots use `VIEW`; Studies also uses `VIEW`, while scenes and Bench use `POSE` for a motion. Some overlap in intent exists, but their contents and defaults differ. |
| Photography and lighting | Cleanup's selected pieces are separate; Prime and Bench also contain photographic wording, and existing studio backgrounds can bundle lighting. Compare the actual wording and template order before replacing or splitting existing consumers. |

`field-vocabulary.json` is the enforced registry of **piece content fields**,
not a master registry of all template slots. Assembly `components` currently
accepts named slots whose names become prompt tokens; `tags` are metadata,
not substitutions, though edit-family tags can influence output routing.
P15 must map all three surfaces and generator defaults/overrides before
proposing aliases or new names. Preserve old consumers and prompts until a
reviewed compatibility transition; purposeful repeated instructions are not
accidental duplicates.

The Alpha underlayer is also used for family routing and generator defaults,
and by scaffolds and animation. Do not silently rename its data key or remove
those semantics to make a template label uniform. Inventory these consumers,
compare clothed outputs and plan a backwards-compatible `WEARING` transition
under P15/P16. Existing excluded/manual experiments remain untouched.

### Outfit-neutral edits

The user clarified that a scene, pose or cleanup edit must not cause the
model to add clothing by default. `WEARING` is optional in the shared Edit
and Cleanup templates; select it when a variant explicitly adapts or changes
an outfit, not merely to describe incoming coverage. Cleanup's selected
fitted/adapted pieces no longer say "fully clothed". Most Background and
Enhance variants, the three-quarter pose pilots and Deluxe omit the outfit
slot; the Plus variants select an alternative outfit. Full-length extension
and Prime outfit auditions retain explicit outfit selections.
Deluxe selects shoes only for seated and relaxed-recline, based on the saved
source text; its other two variants do not select shoes. No output has been
regenerated or visually accepted. Whether models actually retain incoming
clothing, including swimwear, remains a human render-review gate.

P14/P15/P16 must apply this selection rule across remaining source-mapped
variants, check positive and negative wording and preserve explicit outfit
adaptations. Active Deluxe and Full assembly filenames and IDs, and the shared
pose and Full task filenames and IDs, now use purpose-based names. Their
generated output filenames and Gallery catalogue labels still use legacy
naming; their consumers and non-removing transition need review with Harbor.
The unused prior Deluxe piece and existing generated
prompts remain intact, not evidence that the revised data has been published.

### Background source mapping: initial section inventory

The five saved non-Bare Background workflows were inspected read-only. Their
positive prompt section labels appear in this order; the hashes identify the
files inspected, not approved prompt output:

| Saved workflow | SHA-256 | Sections between `Result` and `Likeness` |
| --- | --- | --- |
| `Edit_0b_Background.json` | `036235aedddcfbfee4dd57fc60c203a8fc2db9a7439787011ea45c5770e3cd42` | None |
| `Edit_0b_Background_Basic.json` | `792e59d267f86529865e7e694481b97d159c89559946a6a4f3c5263ea3ea75e4` | Critical details, Bust, Body |
| `Edit_0b_Background_Bust.json` | `797d7e0b9dc4adec63a6fff88fa4494c98e5adb3cb223dbc91cd382e21d97228` | Critical details, Bust |
| `Edit_0b_Background_Enhance.json` | `973370fe000066061cc9b805aaea551ad965739011255298a2c3ee8ebdb9d5f2` | Critical details, Bust, Body |
| `Edit_0b_Background_Plus.json` | `079ac490adca57da600074a807ea2c23b2389a3a78b11765b73607bf7001c46e` | Critical details, Bust, Body |

All five begin with Pose, Background and Lighting, then the edit task and
Result; all finish with Likeness and Wearing. Enhance also has Camera before
the edit task. These are source labels, not a decision to include Wearing
where no outfit adaptation is selected. The current reference template has
a different section order. P14/P15 must compare each supported clause and
negative, identify hero-data versus source-relative attributes, and assess
whether the ordered Cleanup shell can be reused before selecting a Background
implementation. This label inventory does not establish semantic fidelity.

All five sources select the same neutral grey backdrop, frontal lighting and
85mm beauty photography; Enhance additionally pulls back to include the feet.
They clear held objects and other props, remove jewelry, and crop or extend
background borders. Existing `studio/photography/beauty-85mm`,
`studio/lighting/neutral-frontal`, `studio/framing/pullback-full`, and
`reference/pose/preserve-clear-hands` are reusable starting points. The
current pose-preserve pilot fixes hand positions, which can conflict with
clearing held objects. Cleanup's result piece retains jewelry, so it is not
interchangeable with this Background result.

The user approved extracting a backdrop-only base rather than duplicating
lighting. `backgrounds/studio/light-grey-seamless` is the reusable base;
`grey-even` extends it and retains the combined backdrop/lighting text,
negatives and compatible stages for existing consumers. Select the base plus
`studio/lighting/neutral-frontal` when independent controls are needed.
The existing `grey-seamless` is a different mid-grey scene with lighting,
and remains unchanged.

#### Background variant comparison

The five source hashes above were rechecked. This is a supported-intent map,
not an implementation or visual-equivalence claim:

| Source | Variant differences and exposed denoise |
| --- | --- |
| Background | No Critical details or camera section; 0.9. |
| Basic | Adds Critical details with body and source-specific figure details, followed by face/expression/makeup preservation; 0.9. |
| Bust | Critical details contain the source-specific figure detail but not the Body section; also explicitly preserves face/expression/makeup; 0.9. |
| Enhance | Adds full-figure camera pullback and Body details; includes a clothing-removal/intermediate direction that cannot be migrated as written; 0.95. |
| Plus | Adds Body details and an explicitly selected alternative outfit; 0.9. Preserve the supported replacement intent without migrating removal/intermediate instructions. |

All variants request overall pose, position and angle preservation while
clearing held objects; use `reference/pose/preserve-clear-hands` as a
candidate, rather than locking hand positions. Each clears logos, overlays,
props and **jewelry**, crops non-background top/bottom borders and extends the
backdrop as necessary. The current Background Basic task only replaces the
background; the Cleanup task explicitly keeps jewelry and extends existing
scenery. Neither is equivalent as-is. Reuse shared operations where possible
but select an independent Background result/task that clears jewelry and
extends the selected backdrop.

All sources request the same photographic look, strict facial likeness and
negative categories for cropped body/feet, blur, extra limbs/digits, deformed
hands, face changes, text, watermarks and logos. The source also contains
sexualized anatomical wording and related negatives; those clauses are
excluded, not copied or restored with placeholders. A supported character
detail may draw from hero data only when that variant selects it; generic
examples must not hard-code another person's appearance. Review figure and
`KEY_BLOCK` suppression before deciding whether the existing shared tokens
represent Basic, Bust and Enhance correctly.

The source ordering differs from the current reference template. The Cleanup
shell is closer but currently requires Body and Skin lines, whereas these
Background variants have different optional details and no equivalent skin
section. Assess a shared optional section structure and each component's
negative ordering before reuse; do not assume the two templates are
interchangeable. The exact clothing instructions, negative interactions,
selected bindings and source-to-output fixtures for the remaining variants
still require review. No Background variant has been generated or visually
accepted from this mapping.

**WFB1 Background Basic result:** the saved Basic source hash was rechecked.
The existing assembly keeps its ID and output path and selects the ordered
Cleanup shell, separate light-grey backdrop and lighting, clear-hands pose,
and Background-specific edit/result pieces that remove jewelry. Its source
face/expression/makeup preservation is independently selectable. The optional
skin and outfit lines are absent, matching the user's outfit-neutral rule;
the source's selected figure is represented only by a general non-explicit
description. The explicit anatomical detail and associated negatives are
excluded, not a hero-specific anatomy override or an exact-fidelity claim.
The older Background Basic edit piece remains untouched for its other
consumers.

Fixture tests check section order, family routing, appearance and jewelry,
negative compatibility and absence of outfit/skin instructions. Comparing
the shared template before and after the optional sections confirms all
three Cleanup prompts remain byte-identical in fixture rendering. The first
data validation exposed that an additional `cleanup` tag would route the
new task into the Cleanup folder; removing that new tag restores Background
routing. Numbered folders and the other four source variants remain open.

The target is `0_Edit` availability throughout the workspace suite, not only
generic Female or Angel Primes; use the assigned character in filenames where
applicable. Generic Female belongs in **Sovereign Females**. P17/P19/P20 and
rendering R44 must inventory each workspace's applicable subjects, role/input
bindings, filenames, collisions and current generated/manual contents, then
design registration and non-removing routing before implementation. This
target includes workspaces beyond the first female pilot; it does not
automatically activate planned workspaces or invent a subject for brand/card
workspaces. Sovereign Females is now registered as both `referenceWorkspace`
and generic Female home, with the reference execution path separate from
generic deployment. Current
home rules filter by group, hero and broad studio/scene class, not `edit`
alone; assess stage-specific routing without making all studio content home
everywhere. Coordinate source identity and selection with Harbor.

When the revised `0_Edit` and `1_Alpha` work is ready, the user wants all
impacted workspaces republished. First identify the exact affected targets and
changes, preserve existing experiments and manual files, and separately
review generation, workspace registration, deployment, render and visual
acceptance gates. The user selects Sovereign Females and Angel Primes as
initial targets; exact files and safe backup/output locations must be
reviewed before applying. The older Nov 5 generic-first and
later-removal notes below remain history and do not narrow this all-workspace
target or authorize removal in the current round.

**Nov 24 workspace selection:** the user selects Sovereign Females as the
generic Female home for Prospects and Potentials, not Angel Primes. The user
wants both Sovereign Females and Angel Primes considered for the first
publication after the full workflow work is ready. WFR1 in the spine owns the
bounded home registration and reference-job protections; keep existing
repository data paths for compatibility and preserve all current workspace
copies. Later Angel Primes cleanup remains separate, reviewed work.

Read-only inspection found both installations present, each with existing
generic workflows and `zz_` material; Sovereign Females also has existing
reference-job workflows. The current Female Edit preview selects ten existing
repository workflows as new in Angel Primes before the routing change; it does
not reflect the revised unregenerated data. After WFR1, the Female Edit preview
selects ten new files in Sovereign Females; its Alpha preview selects twelve
existing files for prompt/prefix patching and two new ones. Those previews
reflect older generated artifacts, not reviewed new prompts. Existing
workspace copies remain untouched.

The standard deploy backs up changed files under the configured Production
library backup root and patches the SaveImage prefix as well as prompt
values. Current Female prefixes still contain `angel-primes`; resolve both
the desired output destination and an authorized safe backup location before
applying. Inspect the exact preview again after generation. Do not use setup
or cleanup as a shortcut: they can move files and require a separate reviewed
scope. Male remains at Angel Primes; a Sovereign Males workspace is future work.

The user selected a separate local backup with each workspace installation,
outside its active workflow tree, rather than a Production or central backup
location. Back up changed workflows incrementally, not whole workspace
copies; do not prune older backups without separate review. The current shared
backup and receipt helpers serve deploy and other operations, so WFR2 selects
a deploy-scoped, opt-in implementation and fixture tests without altering the
other operations' existing behavior. That option now stores changed files
inside each workspace install, outside its workflow tree; a receipt records
their paths and hashes. Preview reports the planned location, and the
read-only backup-check launcher verifies an applied run. Fixture tests cover
isolation, unchanged files, collisions, tampering and receipt failures;
no real workspace backup has been written or restored. Publication and live
workspace writes remain separate gates. Do not substitute Harbor's live Sandbox.

The source intent is a clean, usable image and no unwanted source-outfit
remnants. Supported adaptations may directly select a clothed target outfit
or a clothed neutral base. Do not generate or migrate explicit sexualized
instructions or instructions for an unclothed intermediate of a real person.
Mark omitted or materially adapted clauses and affected workflows in P14,
without reproducing explicit source text. A non-`Bare` filename is not proof
of eligibility: the inspected Deluxe drafts and Enhance Pose include
unclothed instructions. Their existing artifacts remain untouched; do not
claim an exact migration or visual equivalence for exclusions. The user later
removed P18's manual-only Deluxe gate; the other review boundaries remain.

### Supported Edit family fixture results

The following are supported adaptations, not exact source migrations.
After the user's structure clarification, the four Deluxe and two pose
auditions also select the shared ordered Edit shell. They preserve the
selected pose and source-identity policies, full framing, optional
footwear, denoise and outfit omission; face preservation is intentionally
repeated as an end anchor. Bedroom backdrop and lighting are independent
pieces, and existing bundled background pieces remain untouched. Existing
generated prompts and reference bindings have not been regenerated or
changed. This covered 18 generic Female Edit assemblies then present, not
every saved source or workspace; exclusions and acceptance remain open.
The [prompt structure](../../../art/prompt-structure.md) records the ordering,
vocabulary boundaries and later-stage inventory.
The separate [omissions ledger](../../../art/prompt-migration-omissions.md) records
known omitted and materially adapted intent, neutral alternatives and sources
still needing comparison. It is not yet a complete clause-by-clause audit.
After the six-card migration, 183 generator, Deluxe, workflow and reference
execution tests passed; the repository check also passed. These are fixture
and data checks, not installed or visual acceptance.

Background standard, Basic, Bust, Enhance and Plus use the ordered shell, replace
the backdrop, clear jewelry and keep lighting independently selectable.
Background Enhance adds camera pullback; Plus explicitly selects a replacement
outfit. The Bust source's distinguishing detail now has a separate neutral,
reusable figure selection rather than a full Body section. This is a
generic approximation, not the identity's own physique or a verbatim
migration; its source and detailed comparison remain preserved and open.
Basic, Enhance and Plus also select this neutral detail, independently of
their overall Body selection, because their saved section inventories include
both. Standard Background selects neither. The rechecked saved Cleanup,
Deluxe, Enhance and Full sources also contain Bust and Body sections, so their
corresponding supported assemblies select the neutral detail. The four Deluxe
assemblies now select the shared runway figure rather than source-physique
preservation, matching the source's general figure direction; face and hair
preservation remain selected. The two separate three-quarter Edit pose
auditions still preserve source physique.
Reusable figure, gaze and lighting choices now include an initial
decomposition of the manual anatomy notes. A separately selectable subtle
rim light preserves the lighting idea without selecting the note's background
or mood. The
[category inventory](../../../art/prompt-migration-omissions.md#anatomy-note-decomposition-inventory)
keeps remaining comparisons open. After these additions, 190 generator,
Deluxe, workflow and reference-execution fixtures and `bin\check.cmd`
passed; no character identity, generated prompt or workspace was changed.

Enhance Basic, Plus and Pose preserve scenery and select identity hair, eye
and skin details. The generic identity uses source-relative appearance;
named identities can provide their own values. Plus selects a replacement
outfit. Pose selects a different pose and expression, so its camera piece
does not instruct the model to retain the original pose. The unqualified
Enhance source's distinguishing removal intent cannot be reproduced; no
misleading duplicate was added. Source-specific anatomical and removal
instructions are excluded from the adaptations.

Full now uses the ordered shell, preserves source scenery, hair, eye color
and skin tone, clears props and jewelry, and extends the existing outfit.
Its exposed source denoise is 1.0; this is not a quality recommendation.
Source-relative appearance pieces occupy the existing hair, eye and skin
tokens in its selected key block, even when the identity provides different
values. Newly extended areas are synthetic, not recovered source details.
Further comparison of source wording and negatives remains open.

| Source | SHA-256 |
| --- | --- |
| `Edit_0e_Enhance.json` | `80ef0a3460b9503ea7be40adf4898049878438085c70dea3ec5879bd0dba312f` |
| `Edit_0e_Enhance_Basic.json` | `9aee6c58a621623730f9586f6b0e568a0f68ac64dd483fecdae9840d79feebc7` |
| `Edit_0e_Enhance_Plus.json` | `e3b90bf057016ad4ba06b412e74261f3be097c89334a12f565fcc07234df373a` |
| `Edit_0e_Enhance_Pose.json` | `6ccbc62c39d3cc5df62b8c47f261b3146cc85b3efa970b0836fa605570e21d2b` |
| `Edit_0f_Full.json` | `b30d06b55893fd872f613ad1ce8e53af3984cc9375ddf4970da444b339b10763` |
| `Edit_0d_Deluxe_Lying.json` | `4fb6bd2eef54ebe6d855cde09fdab52ec15be1218d2150d4e77db36a3bfe83e0` |
| `Edit_0d_Deluxe_Relaxing.json` | `8e06132a7bddff74b08e207ae8fd91cdc12eeb71363665ee051bd5fe1e24bae7` |
| `Edit_0d_Deluxe_Resting.json` | `5bd3dae5feaba0b0ddad7aab7988d2df03a3048dfeccd2067fe292bca48520f4` |
| `Edit_0d_Deluxe_Sitting.json` | `277954fbf30c4d7b8ca1ede42db8d10698503f7ea43c89f3a5a5034f6d9c8f09` |

The four existing Deluxe data pilots cover seated, reclining, side-resting
and supine views, with shoes selected for two and no default outfit
instruction. Source comparison showed they clear props and retain existing
jewelry; the initial jewelry-removal interpretation was later corrected as
recorded above. Their denoise metadata follows
the exposed source settings: seated and side-resting 1.0, reclining and
supine 0.9. This metadata is not a validated render-quality recommendation.
Their sources contain excluded directions. Do not equate fixture
coverage or the later additive installation with source fidelity or visual
acceptance.

The generator fixture suites passed 41 tests after these changes; the art
schema and links validated, the isolated quick validator passed 19/19, and
`bin\check.cmd` passed. Cleanup fixture prompts remained byte-identical.
The workflow-scope check stopped at two quality-inventory failures because
`tools/art/test_machine_tuning.py` is not selected by the validation launcher;
the remaining workflow-scope suites were not run by that command.
No prompts or workflows were generated, deployed, rendered or visually
accepted. Numbered-folder compatibility, output-prefix migration and
workspace publication remain separate pending gates.

### Prime source comparison and next decision

The nine saved Prime workflows were inspected read-only and hashed below.
All expose denoise 1.0. Their prompts use a common ordered structure: pose,
background, lighting, camera, edit, result, identity details, body and
likeness, followed by selected outfit and appearance details. Several also
contain instructions that cannot be carried over as written. These hashes
identify the observed sources, not approved outputs or frozen graph behavior.
All nine saved sources were rechecked against these hashes and contain a
separate Bust section. Generic Prime and the eight source-inspired outfit
assemblies now select the reusable neutral figure detail. The two older
three-quarter outfit auditions continue to preserve source physique without
that selection. This is a supported approximation, not an exact migration.
The ordered Edit and Alpha reference shells now place the selected figure
detail between Hair and Eyes in the critical-details block, with Skin and
Body following. Fixtures also verify that cards without the selection retain
their prior rendered output. Source-clause and negative review remains open.

| Saved source | SHA-256 |
| --- | --- |
| `Alpha_1_Prime.json` | `d426fd715d5ab8ad742bb43e77cd4e2f437cebd245732d893fbcb1f7bb7245c9` |
| `Alpha_1_Prime_Celestial.json` | `5a72eaa15243d6235d487d9b8152758f9f835dce021931d8a1b1b5786e7c9f40` |
| `Alpha_1_Prime_Celestial_Skin.json` | `9271d6bb11e1e65232d6bc786fe3cd78ae0b458b663e301816ba6a6e0c9f3e59` |
| `Alpha_1_Prime_Gown.json` | `1dfc4d4afe208555a95968b0eb11ca59abce6b5f31fd6722a8915c7666f4b917` |
| `Alpha_1_Prime_Halter.json` | `cdc272f21271cfc162a2eab76a67aa94548eeeabb9ebc32d260b8c227771ed50` |
| `Alpha_1_Prime_Outfit.json` | `b5ce1c71ee937a8e12b8fb25e804666f1ceb3d929321224e781730cf4aed3421` |
| `Alpha_1_Prime_Outfit_34.json` | `0c161f0e923c965b8e7ced364fd86656e360fd2f634037a842a7773d969ae7a6` |
| `Alpha_1_Prime_Pushup.json` | `4c676fbb2cbd6884b8129c0f38a5fc746bfd76214d7ff75258bd3ea208b9381c` |
| `Alpha_1_Prime_Silk.json` | `ba9b03b67723c0c4bbe989f6becb8e157cd1d2829fd25dba30fe3291accf20b2` |

`Alpha_1_Prime_Outfit` calls for both an A-pose and the same incoming pose.
The user selected the A-pose: "It's probably supposed to be the A-pose".
Do not combine those conflicting instructions. The `Outfit_34` and Gown sources select
three-quarter views. The two existing outfit auditions preserve the source
appearance and outfit; they are not yet source-faithful versions of the
nine saved workflows. The saved Prime and Edit prompts share the broad
pose, background, lighting, camera, edit, result and identity ordering, but
Prime selects an A-pose, outfit and appearance styling that an Edit may
omit or preserve. Prime's ordered adaptation now uses the same Alpha
reference template as the newer outfit variants, with those sections
selected by its assembly. It selects a palette-driven two-piece swimsuit,
bare feet, source-relative hair/eyes/skin, natural styling and the A-pose;
unsupported source details are omitted. This is a supported adaptation,
not an exact transcription. Existing generic Prime generated output has not
been regenerated. The older `pose-female-human` template remains unchanged
for its other consumers.

The unchanged female pose template still has 11 Angel Primes and 12 Drakn
Sisters Prime cards (including two Drakness variants), plus 44 Alpha footwear
cards and 318 later pose cards. Named sisters can select their own underlayer,
finish and footwear through identity defaults or card components; footwear
cards also consume a different input and denoise range. Switching all of
them to the generic Female assembly would discard those distinctions.
WFA1 must map and fixture-test those identity, input and wardrobe choices
before a broader template transition; this generic pilot is not that
transition.

For the requested Bench/Studies review, the generic Female Bench currently
has standing, walking and dynamic motion cards. The three-quarter Studies
view is an A-pose-derived reference-library view, not the Bench hand-on-hip
motion. Their shared notions of pose do not make `VIEW` and motion `BODY`/
`POSE` interchangeable. Keep these cards and outputs in place while selecting
which capabilities to add to Prime or Studies; no relocation is implied.

#### Prime outfit layout and compatibility

The canonical [art-data folder convention](../../../../data/art/README.md#card-and-output-folders-families)
derives the same phase/family folders for assembly cards, prompts, workspace
workflows and image prefixes. Related cards form a family; single-card groups
stay flat. The user selected `1_Alpha/4_Outfits` for outfit auditions,
leaving `1_Prime` focused on the Prime image. A first supported,
source-outfit A-pose adaptation now uses this new phase, independently
selected appearance and existing shared backdrop, lighting and cleanup
pieces. Source-specific exclusions remain; it is not an exact migration.

`art_layout.family`, `phase_path` and `parse_dirs` now route outfit cards
through `4_Outfits`; the validator checks the assembly and output paths.
The workflow index derives the SaveImage prefix from prompt directories;
`workspace_subdir` uses that prefix. The new family explicitly selects the
`photo` input role. Fixture tests cover generic Female and a named character,
including the workspace subdirectory, and check that a legacy Prime outfit
filename and the new filename do not collide. `takes_photo` remains false
for an outfit-family item even though its input role is `photo`: Qwen
creation therefore selects the default edit master and does not create
alternate-flow copies. The A-pose and edit masters currently have the same
node-type counts, which does not establish graph equivalence. Review graph
settings and intended alternate-flow behavior before changing either rule.

The two legacy Prime outfit prompts and their generated workflows already exist.
The workflow index and deployed-file inventory use workflow names as keys,
so retaining the same filenames in both old and new prompt paths could
silently collide. The reference runner also binds the two existing prompt
paths directly. The two assembly cards now live in `4_Outfits`, with new IDs
and distinct output filenames. Their old generated prompts and reference
bindings remain unchanged, but those old prompt paths no longer have
corresponding assemblies. Coordinate a non-removing transition with Harbor
before changing the bindings or retiring historical artifacts; verify
installed card/prompt/workspace/output routing and collision handling.
The generator's `--cleanup --yes` removes unselected `.txt` files from
directories touched by a run and does not consult reference bindings. These
legacy prompts can therefore be selected as orphans; do not apply cleanup
to their directories while they remain referenced. This also applies to
other retained legacy reference prompts after assembly renames.
No generated or installed files have been moved or removed.

The source-outfit A-pose is joined by a source-outfit three-quarter
adaptation, and by source-color gown, halter and silk outfit adaptations.
Each uses the same Alpha template and independently selected pose, lighting,
backdrop and wardrobe pieces. They carry supported source intent, not the
complete saved prompt. The Halter adaptation now selects a front-facing
relaxed stance; Silk selects a front-facing staggered stance, matching
supported pose cues rather than defaulting either to an A-pose. The
remaining Celestial, Celestial Skin and Pushup sources still need a scoped
comparison and disposition; do not treat these adaptations as their
replacement. Focused generator, workflow and reference-execution fixtures
passed 182 tests and `bin\check.cmd` passed. An earlier isolated validator
smoke passed 19/19 checks. No generated prompt or installed workflow has
been verified for these variants.

The two older grounded and relaxed outfit auditions now also select the
ordered Alpha shell. They retain their own pose, source-face, physique, hair,
outfit and full-framing policies, while selecting separate backdrop, lighting
and photography pieces. Their original generated Prime prompts and reference
bindings remain unchanged. The older reference template remains in place;
183 generator, Deluxe, workflow and reference-execution fixtures and
`bin\check.cmd` passed after this transition. This is not workspace
publication or visual acceptance.

The user clarified that source fabric and colors are both useful, alongside
color-only experimentation. Gown and halter therefore also select reusable
source-fabric-and-color pieces. A two-piece option retains source fabric and
colors without also requiring silk; the silk option independently selects
silk and source colors. The material policy is one shared piece combined
with each outfit/color selection. After this composition change, 129
generator and workflow fixtures and `bin\check.cmd` passed. Material and
color preservation still need render and human review. Ordinary edits with
no outfit transformation do not acquire these instructions.

### Layout, verification and rollout

1. Inventory source-to-set mappings, existing JSON and all affected current
   consumers before proposing replacements. Map `0b_Background`,
   `0c_Cleanup`, `0e_Enhance` and `0f_Full` naming against today's
   `background`, `cleanup`, `enhance` and `full` paths. `art_layout.py`,
   set/output validation, workflow prompt indexing, reference execution,
   tests and documentation all participate. Review collision-safe,
   non-removing compatibility and the effect on existing workflows; do not
   rename, prune or overwrite installed/manual artifacts in this round.
2. Review P14/P15's per-variant ordered positive/negative mappings, explicit
   exclusions, selected defaults, input roles and reusable versus missing
   pieces with the user. The user approved starting with the three Cleanup
   variants under WFC1; remaining families retain their source review and
   transfer gates before edits to templates, sets or tooling.
3. Implement approved slices additively while retaining existing pieces and
   coverage; the reviewed Cleanup Basic behavior replacement is deliberate.
   Verify non-explicit prompt order, repeated details, attribute precedence,
   target-outfit and accessory choices, negative conflicts, input roles,
   stable IDs and layout/consumer compatibility. Run targeted generator,
   schema/validator and workflow tests plus `bin\check.cmd` for art data.
4. Separately select exact source inputs, workspace and publication scope.
   Drakness was the previously intended first pilot; confirm the target
   before the eventual all-impacted-workspace rollout. Preview generated
   additions and changes without removing any existing workflows. Generation,
   deployment, rendering and human visual acceptance each require their own
   gates; no visual success follows from a prompt or passing test alone.
5. After the approved static work, keep dynamic/custom prompt integration and
   `zz_shots` replacement under P11/P12/P19/P20 and rendering R16/R44.
   Harbor owns Gallery, studio, identities and intake; coordinate shared
   selection/lineage interfaces and reference consumers before changing them.

Open review decisions: the finalized source set and supported per-variant
outcomes; exact Bench/Prime/Studies mapping; non-removing path transition;
and the first target workspace. Existing unfinished inputs and exclusions
block only their affected slices, not this planning comparison.

### WFC1 Cleanup source binding and approved mapping

The three selected saved Cleanup files were read-only hashed for this slice:

| Source filename | SHA-256 |
| --- | --- |
| `Edit_0c_Cleanup_Basic.json` | `c9c499f764472035c581e650368be5f8d95109e8252b0751e6e9ef051894e7ae` |
| `Edit_0c_Cleanup.json` | `9dca18ae97f2af2feb249b9fb60912f5e09a3a6352bb03b2da88e6565143e0ea` |
| `Edit_0c_Cleanup_Enhance.json` | `a08fb72d4541e31b1b2a6919b93539beb2e3cea0a1ede9a0b5d65649aa7dee19` |

Use the source order: pose; background; lighting; photographic style;
optional camera; edit; result; supported critical details; likeness; clothing.
The common cleanup removes overlays, held objects and non-jewelry accessories,
trims non-image borders and retains jewelry. Hair/eye colors remain from the
source; the chosen skin piece requests the slight tone adjustment. Basic
explicitly repeats the existing outfit in the result and clothing sections;
Cleanup lacks that result wording; Enhance adds the full-figure camera and
an outfit change. The supported adaptation must remain clothed: omit
sexualized anatomical wording, its corresponding negative terms, and the
source's revealing-clothing instructions rather than claim exact fidelity.
Record any other necessary difference before representing a variant as
accepted. The current `cleanup` folder and IDs remain in place until the
numbered-folder compatibility transition is separately reviewed.

**WFC1 result:** the generic Female Basic, Cleanup and Cleanup Enhance
assemblies now select the shared ordered template and reusable pieces. The
Basic assembly keeps its existing ID and output path; the other two are
additions. Backdrop-specific negatives follow the selected component, and
components without negatives remain selectable. The supported clothing and
body descriptions are deliberately non-explicit; they do not reproduce the
excluded anatomical or revealing-clothing instructions, and the generic
figure is not a hero-specific anatomy override. The three source hashes
above were unchanged on recheck.

**Cleanup negative-prompt follow-up:** the user observed that overloaded
negatives can produce worse results and requested concise, targeted lists.
The three saved Cleanup sources were rehashed and their non-intimate
negative categories compared with the assemblies. The shared Edit shell
now uses `extra digits` and omits the prior stylization tail; the selected
hair and facial-preservation pieces consolidate overlapping negatives.
This also affects the other assemblies selecting those shared pieces,
including the two existing Alpha outfit auditions. The positive instructions
are unchanged. Fixture comparison and visual acceptance remain distinct;
the user's observation is not a controlled measurement.

**Shared-piece organization follow-up:** the newly introduced source-relative
background, pose, appearance and wardrobe pieces live under `reference/`;
the new figure, camera, lighting and photography pieces live under `studio/`.
Cleanup selects those shared paths, while its prop-clearing result remains
under `edits/policies/`. Previously existing edit policies and consumers are
retained. The art-piece schema now identifies reference, figure, lighting and
photography pieces independently of the edit stage. These placements and
declared compatibility do not change another template automatically; Prime
and later stage mappings and visual acceptance remain open. The three
mock-rendered Cleanup prompt hashes were unchanged; an Alpha fixture renders
the selected shared controls. Focused generator/schema tests, the isolated
validator smoke suite and `bin\check.cmd` passed.

The 37 targeted generator, Deluxe, workflow routing and denoise tests
passed; art schema/cross-file validation and `cmd /c bin\check.cmd` passed.
Prompt generation was exercised with file writes mocked, not published.
No manual workflow, installed workspace, existing prompt output or source
image was changed. The new assemblies and output have not been generated,
deployed, rendered or visually accepted. Numbered folder routing, remaining
families, per-hero application and user review remain open under P14-P21.

## Nov 23 Beacon workflow planning companion

### Source-first reset and priorities

The user has substantially reworked `0_Edit` and `1_Alpha` on the other
machine. Restart **source discovery and migration planning**, not the
repository, workspace or library. The old 31-file inventory and existing
`0_Edit` pilot are historical evidence and prior art, not the current
source set or an accepted replacement. P10's delivered pilot remains
delivered; its existence does not satisfy the revised goal.

Work in this order, without activating holding implementation tasks merely
by recording them:

1. **User preparation:** finish and identify the intended manual `0_Edit`
   and `1_Alpha` workflows and any supporting art data. The user will set up
   a local ComfyUI workspace and identify the sources when ready. Agree on a
   private transfer/location and inspect possible embedded paths or other
   sensitive metadata; do not put private material in Git. Complete workflow
   JSON is preferred because prompts, graph connections and settings matter;
   preserve original bytes and extract text read-only for review.
2. **P14/P13, source inventory:** bind the selected actual files and hashes;
   inventory variants, prompt text/order, graph/settings, input roles and
   supported or excluded instructions. Compare existing pilot and older
   drafts as evidence, not as the authoritative new set. Resolve missing
   or conflicting sources with the user.
3. **P15/P21/P11, design and mapping:** map source instructions to reusable
   art data, components, templates and assemblies; reconcile tokens and
   deliberate emphasis with existing schema and stage inputs. Identify
   shared rules versus workspace defaults, person-specific overrides and
   per-job changes. Review each proposed mapping before implementation.
4. **P16/P4/P5/P6, implementation and acceptance:** after the applicable
   spine transfer and explicit source/implementation approval, implement
   bounded families and test prompt fidelity, graph behavior and branching.
   Compare supported recipes with the identified manual sources and obtain
   user visual acceptance under separate render authorization. Do not
   represent a test, transport pilot or generated file as visual acceptance.
5. **P17/P19/P20, static rollout:** after reviewed source fidelity and the
   relevant workspace mapping, preview regeneration and deployment of the
   selected static workflows. The user wants refreshed `0_Edit` and revised
   `1_Alpha` workflows in all impacted workspaces; Drakness was the earlier
   proposed first pilot, not a confirmed first target. Confirm the source set, workflow
   coverage, workspace and proposed changes before applying; publication
   follows the applicable task-transfer, validation and preview gates.
   Preserve manual, curated, selected and existing workspace material until
   replacements and retention are reviewed. Publication is not a render
   or human acceptance.
6. **Later custom and dynamic integration:** P19/P20 and rendering R16/R44
   own workspace routing, source-bound jobs and lineage; P11/P12 own input
   and promoted-output contracts. Design a first-class manual/custom prompt
   path within the real phases, including user edits in ComfyUI and a
   reviewable path back into reusable templates/data. `zz_shots` supplied
   useful examples and a pullback route; eventual replacement is desired,
   but inventory, mapping, retention, verified replacement and separate
   approval precede any retirement or deletion. Do not assume a generic
   rename alone delivers this replacement.

There is no need for a new plan or to archive this one: its open tasks,
preserved sources and linked rendering owners still have independent value.
The [execution spine](../../2026-11-05-priority-reset.md#execution-spine) continues
to select WF1 planning only; implementation, generation, deployment, render
and library mutation are not authorized by this update.

### Phase direction and unresolved contracts

| Area | User direction; target, not a claim of current implementation |
| --- | --- |
| Selection | Choose a Gallery image, defaulting to its 944x1104 full version, with head and chest alternatives. Select one or multiple workflows. Exact directory and workspace naming remain open. |
| `0_Edit` | Optional, general exploration/preparation of varied source images before official character generation. Edits should normally work independently; a selected near-success can receive a further standard or custom correction, or proceed to Alpha. No mandatory edit chain. |
| `1_Alpha` | Prefer direct Gallery-to-Alpha generation of the desired character foundations, including bikini and bare variants; use a selected edit when the input makes direct generation unreliable. Studio background, lighting, character traits and poses matter. More than the current A-pose may be useful; default to all applicable poses, allow subsets and consider collections once the inventory is known. |
| `2_Studies` | Optional exploration of selected Alpha images, including hair, head and poses; a selected study can itself feed later work. |
| `3_Layers` and later | Layers are optional tests and possible inputs to `4_Wardrobe` and beyond. The selected Alpha Bare image often works best as the downstream default because underlayers can bleed into later art; an individual workflow can use another selected Alpha, Study or Layer result. Prime may remain the character's golden reference; exact per-role defaults are open. |
| Output | Inspect results before choosing which ones return to the person's Generated library; a viewer is desired, not assumed implemented. Preserve original photo identity through generated outputs; keep intermediate image/workflow history separately without imposing a complex filename. Exact paths, format and retention stay open. |
| Generic art | Preserve source-specific features such as hair/eye color for an identity without card art; use workspace-level generic figure defaults with selective persistent per-identity art adjustments. The user wants these library-side definitions outside Git until character/card assignment, then carried into art definitions. Field semantics, precedence, storage and promotion remain to be designed with Harbor. |
| Static and dynamic | Share underlying phase recipes. Static workflows support direct ComfyUI experimentation; the longer-term preference is on-demand generation with source-photo IDs and traceable history. Neither general dynamic execution nor workspace integration is claimed delivered. |
| Creative input choice | Let the user try an intentionally unusual image without a pose/appearance compatibility warning or block. Continue to enforce actual source integrity, safety, authorization and technical graph requirements; this does not imply every recipe produces a good result. |

Harbor owns Gallery, studio, identity metadata and Generated-library
behavior. Beacon owns workflow/ComfyUI integration; agree source IDs,
selected-input and result/lineage interfaces with Harbor before either side
implements shared behavior. Generated images do not become likeness-core
evidence. The existing safety and exclusion boundaries remain in force.

The current [art tutorial](../../../art/tutorial-art.md#the-image-chain-from-bare-skin-to-scene)
and [armor template](../../../../data/art/_templates/heroes/4_Wardrobe/armor-human.txt)
describe today's conventional A-pose/Alpha input assumptions, not proof
that revised direct-source variants work. Exact pose coverage, stage
compatibility, source-to-output lineage, naming, collections, promotion and
manual/custom workflow persistence remain open for source-backed review.

The user assigns Harbor the likeness, Gallery, studio, intake and image
processing continuation, including unresolved library-planning questions.
Beacon focuses on ComfyUI workflow generation/integration and assists
Harbor's library work only when he directly requests a bounded task. The
[handoff](../../../handoffs/_archive/superseded/2026-11-23-library-studio-planning/README.md)
retains the library owners and exceptions. This is a division of work,
not acceptance of pending results or permission to change shared workspaces.

The user wants to return to source-faithful `0_Edit`, `1_Prime` and
`2_Bare` workflows, but is still sorting newer refined edit prompts.
P14/P15/P16 continue to own fidelity, mapping and tested implementation;
do not treat the older 31-file inventory as the finalized new source set.
Wait for the user to identify the refined sources, then bind their actual
bytes and review supported wording/order before changing templates.

The requested direction includes static workflows for established card-art
categories such as Angels, Sisters, Bound and Dragons, alongside dynamic
on-demand generation for Models, Prospects and Potentials without a
pre-generated workflow per person. Apex may use both static and dynamic
workflows; Forge and Lab may retain some early-stage static workflows and
also use dynamic jobs for selected images. Exact stage coverage, tier
mapping, input and prompt selection, persistence and UI/CLI/API behavior
remain decisions, not delivered capability. Custom prompts and an eventual
replacement for manual `zz_shots` are in scope for planning; preserve all
existing manual/curated shots until a separately reviewed migration.

[WF1 in the spine](../../2026-11-05-priority-reset.md#execution-spine) selects
only a source-grounded current-versus-target map and handoff interfaces.
Reuse P17/P19/P20 for workspace mapping and P21 for section order;
[rendering R16/R44](../superseded-prompts/2026-10-25-reference-rendering.md#oct-27-category-aligned-workflows-and-source-faithful-recipes)
owns source-bound job/route and stage lineage. The existing bounded
reference-job transport is prior art, not proof of a general dynamic
workflow system. Harbor owns the Gallery/library selection and generated-
result side; agree the boundary, IDs, accepted inputs, receipt/lineage and
failure behavior before either side implements shared integration.
No generation, rendering, deployment, Gallery mutation or template rewrite
is authorized by this planning lane.

**Nov 5 sequencing clarification:** Production cutover is not an additional
prerequisite. After trusted cast review/selections and explicit resumption,
use verified sandbox inputs with recorded source bindings for supported
fidelity/pilot work. Shared workspace/selection deployment retains its own
preview and approval gates. The active installation remains untouched.
The [priority map](../../2026-11-05-priority-reset.md#critical-path-versus-work-that-can-wait)
owns the wider sequence; PR3 still owns the later Production comparison.

**Oct 30 source coverage:** `edit_and_prime_templates.md` reinforces
P14's exact manual-nuance ledger, P15's data/component/token mapping including
camera and lighting, P16's one-workflow-at-a-time fidelity/regression checks,
and P7/P9 documentation/rationale. Review the current manual files again at
resumption; applying lessons to existing workflows requires explicit
before/after tests. This is future migration work, not permission to generate
or rewrite all templates during the rebase pause.

**Nov 2 experimental Deluxe drafts:** `prompts/_edit/deluxe` (six
`0_edit_0d_deluxe_bare_*` pose variants) is committed as the user's
experimental pose work. It was deliberately outside the historical 31-file
inventory; at the time, inclusion in the revised source set needed user
selection. No tool automatically reads the draft folder.

- [x] **P3 you** P18 The user removed the Deluxe manual-only gate. Supported
  variants may be integrated into the pipeline, with source drafts preserved
  and per-variant fidelity, exclusions and visual acceptance tracked in
  P14/P15.

**Nov 3 Sovereign Females workspace note** (`sovereign_females_workspace.md`,
verbatim at the end): Sovereign Females is the `referenceWorkspace` in
`workflows/workspaces.json` but has no `workspaces` entry, so generation does not
manage it. Its install holds `alpha`, `Reference` and `zz_shots` (255 workflow
JSON files; 38 `zz_` files still named `Angelica_*`). Direction: Sovereign
Females (and later Sovereign Males) become the generic experimental
workspaces; the generic female/male pair leaves Angel Primes; each workspace
receives only the workflows in its scope, chosen by configuration. Follow the
manual prompts' ordering of pose, background, camera and other details, and
check whether it should apply to all templates (P14/P15). The old Prime/Bare
`bare` examples can go once the new prompts replace them.

- **P19 [transferred 2026-12-03 to WFP2 and WFP6]** Verify the workspace inventory and old-to-new
  reference/collision map against the Nov 5 scope decisions below;
  bring remaining conflicts to the user one at a time:
  what Sovereign Females/Males contain versus Angel Primes and the Drakn
  workspaces, the phase-integrated custom-prompt replacement for `zz_shots`,
  including migration and retention, which old
  `bare`/Prime items retire, and conflicts with older docs, `_sets` and current
  generation flows.
- **P20 [dropped 2026-12-03; replaced by source-subtree workspace selection]** Add Sovereign Females first (Sovereign Males later,
  separately selected) to
  `workspaces.json` with scoped workflow selection (which templates or stages
  go to which workspace). Preview owned generated replacements while
  preserving curated/manual files. Review the `Angelica_*` `zz_shots`
  mapping against the eventual replacement; a generic rename is not
  replacement or permission to retire the originals. Remove the generic
  female series from Angel Primes only after the accepted female pilot; male
  removal/deployment is deferred. Use sync previews and tests. Gate: P19
  mapping and this plan's resume gate.
- **P21 [done; delivered by earlier slices]** Compare the manual prompts' section order (pose, background,
  camera and other details) with every template family, and propose an
  ordering standard as part of P7. Gate: P14 ledger.

## Nov 5 16:35: bounded workspace decisions before implementation

**Later studio direction:** the user selects original Gallery-photo workflow
inputs only from a workspace's own tier but allows generated-image inputs
from other tiers, including after Gallery pullback, while cross-tier likeness
comparison stays separate. Coordinate the future tier/workspace mapping with
[LY16/LY17/LY18](../superseded-library/2026-11-02-library-layout.md#nov-21-multiple-studios-and-transition-proposal);
the user selects physical Generated folders per person, while generated-image
ownership and other pullback details remain open. This is a future contract,
not an implemented mapping or permission to change the current pilot or
workspace. The user selects a Sister/Angel's person as exclusive to that
character rather than also used for generic cards; coordinate the role
restriction and generated-input interactions with LY18.

Under delegated safe-planning authority, use the existing generic-first
direction rather than add another workspace scheme:

| Surface | Planning decision / implementation owner |
| --- | --- |
| Sovereign Females | Generic supported female test-bed recipes and neutral reusable shot templates only, selected explicitly in configuration; no generated per-person workflow forest (P19/P20) |
| Angel Primes / Drakn Sisters | Preserve character-specific workflow sets and input/identity bindings. Remove only the generic female series from Angel Primes after its accepted replacement is deployed and checked (P17/P20) |
| Sovereign Males | Later separate scope; do not make male setup/removal a prerequisite for the female pilot or silently deploy it with P20 |
| Generic `zz_shots` | Preserve the existing shot/template identifier, model/stage/variant distinction and references; remove misleading fixed-character naming only through an inventoried old-to-new map. Add deterministic disambiguation if generic names collide, never overwrite (P19/P20) |
| Named-person requests | On demand, bound to verified source identity/category and frozen job context; use rendering R44's shared naming builder rather than another workspace-specific output convention |
| Experimental/manual drafts | The user removed the Deluxe manual-only gate; review and integrate supported variants while preserving source drafts and curated/manual installed workflows |
| Retirement | Preview owned generated replacements/removals, retained manual/curated files and references; retire old generic examples only after accepted replacement and link/input checks |

These are scope/default choices, not implemented workspace registration or
template/output renaming. P19 stays open for the actual inventory, collision/
reference map and any conflict with sets/manual workflows. P14-P16 current
source fidelity and P6 user visual acceptance remain; no prompt wording,
art data, generators, config or installed workspace was changed here.
P20 must start with the female pilot, not interpret its older "then Males"
wording as permission for a combined reset. R44 owns executable output paths
and lineage; this section deliberately creates no competing path builder.

## Oct 27: source-faithful prompt reconciliation and Female test bed

The user's complete 11:05 chat is preserved at the end of this plan.
The [intake review owner](../superseded-library/2026-10-23-image-intake-preparation.md#oct-27-1105-review-driven-crop-erase-and-framing-refinement)
preserves the separate feedback document and owns the immediate crop/erase/
framing benchmark. Neither new prompt renders nor the full rebase should
outrun that review. The previous shared preservation recipes were deliberately
narrow pilots, **not exact migrations of the user's manual prompts**. Their
successful transport/rendering does not accept their wording as replacements.

The manual drafts' section order, specificity and separate feature instructions
are source requirements, not suggestions to replace with a generic paragraph.
Preserve supported wording/order unless a contradiction, explicit exclusion
or user-reviewed A/B result justifies a documented deviation. The accepted
three-quarter views are additional Prime variants, not replacements for the
manual A-pose, and Deluxe remains the scene-based family.
At this checkpoint, real-person clothing removal and explicit sexual
instructions were excluded, recorded as exclusions rather than silently
described as exact migrations. The later
[Dec 1 decision](#qa-decisions) permits non-explicit outfit adaptations while
continuing to exclude explicit anatomical instructions.

### Observed data/wording gap

The existing generator already separates `keyDetails`, palette/physique,
shared phrases and component slots. `bust` and `ownBust` both print `Bust:`,
but resolve different sources (shared phrase versus individual physique).
`tokens_for` omits promoted physique fields from the later figure line, so
reuse that mechanism instead of creating parallel permanent Body/Bust fields.
The generic edit template currently emits Face/Hair/Physique/Clothing/Pose/
Framing/Background policies; it is not the manual Pose/Background/Lighting/
Camera/Edit/Result/Critical-details/Likeness/feature sequence.
Generic Female also has adaptive colour language but fixed physique defaults.
Neither that placeholder nor fixed example-person colours should leak into
every dynamic person's resolved prompt.

- **P14 [closed 2026-12-03 by user decision; manual draft migration complete, not implemented as written]** Complete the source-to-output fidelity ledger for the
  user-selected, revised `0_Edit` and `1_Alpha` source set after it is
  available and hashed. The old 31-file `prompts/_edit/female` inventory
  is historical comparison material, not the definitive new source set.
  For each supported instruction, record source file/line, exact wording,
  section/order, preserve/change intent, input role, existing field/component/
  token or proposed alias, and generated destination. Mark contradictory,
  excluded, deferred and already-tested text separately. Explicitly reconcile
  preserve-pose versus replace-pose and preserve-outfit versus change-outfit;
  never concatenate conflicting instructions or call a safe slice complete.
  Use the existing 24-file disposition inventory as a starting point, not
  evidence of line-level fidelity. Source files remain untouched.
- **P15 [closed 2026-12-03 by user decision; manual draft migration complete, not implemented as written]** Reconcile manual labels with existing schemas/tokens before
  adding fields. Keep independently placed Bust and Body instructions where
  intended; map build/torso/arms/hips/legs, hair colour/style/texture, eyes/gaze,
  skin/finish, face/expression/makeup, pose, wardrobe, camera, lighting and
  background to their existing data homes where possible. Record ordered
  emission and intended repetition explicitly; remove accidental duplication,
  not purposeful emphasis. Propose a narrowly scoped extension only for
  a demonstrated missing concept. One person identity record owns permanent
  features; reusable defaults live in shared pieces and temporary look edits
  in a resolved job/card override. Category/cast membership is routing, not
  another copy of a person's anatomy or appearance. Specify precedence and
  visible preserve/change provenance; reject unresolved/conflicting values.
- **P16 [closed 2026-12-03 by user decision; manual draft migration complete, not implemented as written]** Implement and test supported source-faithful template
  families after P14/P15 mapping review, preserving the manual section order
  and independently emitted features. Test two deliberately different
  person-data fixtures plus generic preserve-source mode: no fixed-person
  leakage, unintended duplicate feature blocks, unresolved tokens or mutation
  of identity data. Snapshot ordered positive/negative prompt text and assert
  every required supported source clause is covered. Then compare a small
  source-faithful versus current-pilot A/B using the same source, seed, graph,
  model and settings; document every intentional difference. Generated
  prompts come only from the pipeline, not manual edits. P6 remains visual
  acceptance; P11/P12 and rendering R16 still own branch/lineage contracts.
- **P17 [done; delivered by earlier slices]** Move the generic Female test-bed assembly from
  `data/art/_sets/angel-primes/alpha/female` to the user-requested
  `data/art/_sets/soverign-females/female`, retaining the supplied machine-path
  spelling while the workspace display name remains **Sovereign Females**.
  First inventory every card, heroArt/template/component link, generator/layout
  assumption, group/home/output mapping, default input, scaffold, validator,
  test, launcher/help/tutorial and generated/installed consumer. Show a
  previewed move/reference map; use `git mv` for tracked sources, preserve
  stable art IDs where possible, and regenerate rather than hand-move outputs.
  Decide explicitly whether the generic hero identity needs relocation;
  do not create a duplicate identity merely to mirror the new set directory.
  Add the real group/home mapping (currently absent from `workspaces.json`)
  and prove generation, role routing and deployment to only Sovereign Females.
  Preserve manual `zz_shots`, frozen receipts, selected inputs, Male/Angelo,
  other Angel Primes assets and existing rendered files. Inspect removals and
  path lengths before retiring proven-obsolete generated copies. The target
  is the skeletal test set, not bulk materialization of every library person.

P14/P15 are the immediate prompt work and refine P1-P3/QP4; P16 delivers the
remaining P4/P5/P13 fidelity work. P17 is the approved direction to plan and
execute with reference/preview gates, not a claim that the move has happened.
New dynamic workflows should use category/person paths through
[rendering R44](../superseded-prompts/2026-10-25-reference-rendering.md#oct-27-category-aligned-workflows-and-source-faithful-recipes);
the old `Reference`-only publication direction is superseded for new jobs,
not retroactively for frozen batches. No other plan is closed by this change.

## Oct 25 reference-rendering handoff

The [active reference-rendering plan](../superseded-prompts/2026-10-25-reference-rendering.md)
owns dedicated workspace, frozen per-image requests, batch/API execution and
Gallery results. This plan retains shared female prompt/component review,
`0_Edit` stage integration and Prime/Bare input-role semantics.
The user-created Sovereign Females clone keeps manual `zz_shots` referencing
Angelica; those bindings are historical experiments, not approved generic
appearance-preserving recipes. Offline input freezing, bounded graph binding,
scoped execution/retention and static Gallery export/results are implemented;
permanent template/graph migration remains here and in rendering R2-R5.
Its proposed reference-faithful versus slender/fuller-bust clothed profiles
require explicit preserve/change behavior; do not copy fixed character colors,
hairstyles or automatic cosmetic resets into a supposedly preserving recipe.
An ephemeral rendering context must not change the current generic Female,
cast identities or source manual text. A bounded existing-stage pilot can be
reviewed separately; it does not implement `0_Edit` or accept all flow variants.

## Oct 25, 21:36: Sovereign Females as the formal edit pilot

Use **Sovereign Females** as the first proving ground for formal `0_Edit`,
analogous to the image-processing sandbox. This refines the existing bounded
migration gate, not a separate prompt system or permission for broad deployment.
The later overnight authorization permits documented sandbox execution and
isolated pilot publication, superseding the earlier execution-only permission
gate below. It does not turn the manual binding into a shared generated recipe.
This plan remains the owner of stage/schema/layout/input-role integration;
the [rendering plan](../superseded-prompts/2026-10-25-reference-rendering.md) owns isolated job
preparation, server execution and Gallery request/result actions.

1. Inventory selected manual `zz_shots` and their matching source prompts under
   P1/P2, preserving originals. Angelica bindings are examples to disentangle,
   not generic appearance defaults to copy.
2. Resolve one edit variant's intended change/preservation and exact input role.
   P4 implements the real stage across its existing consumers, rather than
   merely publishing a folder named `0_Edit`.
3. Publish generated pilot copies in a separate `Reference` area only after
   source/recipe approval and the rendering root-mapping gate. Compare exact
   input/output evidence before accepting the recipe.
4. Roll out accepted shared recipes incrementally to explicitly selected
   character workspaces under P6. Keep character overrides separate from
   reference preservation; retain existing manual flows until replacements
   are accepted. Do not change all workspaces at once.

`0_Edit` is an optional, explicit ComfyUI stage, not mandatory intake cleanup
or an automatic dependency for every Alpha job. A chosen edit result may feed
Alpha; an already suitable photo may go directly to Alpha. No new edit variant,
prompt, stage implementation or workflow publication is approved by recording
this direction alone.

## Oct 26 acceleration direction: migrate `0_Edit` first, then chain forward

The user explicitly allows a simpler/faster delivery path: prioritize bringing
manual `0_Edit` work back into shared generation (templates + reusable JSON +
workflow generation) as the first major migration, then connect staged
selection forward into Alpha/Studies/Layers/Wardrobes/Scene.

This is an acceleration of existing scope, not a scope reset. Keep migration
incremental, testable and reversible, and keep provenance boundaries that
separate originals/core evidence from synthetic generated derivatives.

- [x] **P1 ai** P10 Implement the first shared `0_Edit` data-driven migration
  slice from `prompts/_edit/female` into `data/art/_templates`, reusable JSON
  components and `_sets` assembly so generated workflows can run without manual
  `zz_shots` editing. Delivered the generic Female `0c_Cleanup_Basic` slice;
  later variants and visual acceptance remain open.
- **P11 [transferred 2026-12-03 to WFP8]** Define stage-input contracts that allow user-selected branch
  progression (original or generated) instead of a mandatory single-chain path.
  Document typical inputs without warning or blocking deliberate creative
  choices; retain technical, safety and source-integrity checks. Align with
  rendering R16.
- **P12 [transferred 2026-12-03 to WFP8]** Define promoted-output directory structure for selected
  generated images so Gallery lineage remains clear by stage and recipe while
  preserving existing identity-core/original boundaries.

## Oct 26 first shared `0_Edit` slice

### Oct 26, 21:48: complete edit migration and audition controls

The user requests bringing back and optimizing the full manual `0_Edit`
collection, with independent component-driven controls rather than fixed
prompts. The approved three-quarter variants include a grounded, forward-foot,
bent-knee stance. The goal is to audition character looks and select useful
Prime inputs, not always preserve the original physique.
The [rendering clarification](../superseded-prompts/2026-10-25-reference-rendering.md#oct-26-2148-character-auditions-not-faithful-body-restoration)
owns the complete verbatim request, audition batch and rendered-resemblance
comparison. This plan owns reusable components, templates and input roles.

- **P13 [closed 2026-12-03 by user decision; manual draft migration complete, not implemented as written]** Inventory every remaining manual `0_Edit` variant and map
  its preservation/change intent, input role and component slots. Optimize
  supported instructions against the user-selected revised sources; the
  older three-quarter recipe is comparative evidence, not the new baseline.
  Migrate in bounded tested families, not a blanket rewrite. Include
  independent face, physique, hair, pose, wardrobe, framing
  and lighting controls, both approved poses, and a preserve-physique control.
  Review `female_anatomy.txt` as mixed source notes, not a preset to inject;
  exclude explicit sexual content and real-person nudification. Record
  migration/visual acceptance or exclusion for every variant. Coordinate R33
  without duplicating ownership of batch execution.

Implementation continuation: five further shared edit assemblies now cover
background-only, conservative enhancement, clothed full-length extension and
the two approved three-quarter pose controls. Their common template resolves
independent face/hair/physique/wardrobe/pose/framing/background/task JSON.
Both poses have distinct reusable view pieces rather than new hard-coded
Python prompts. Generated repo workflows and Gallery/CLI bindings are present;
live visual acceptance, remaining manual-variant review and per-job design
overrides are not complete. P13 remains open rather than treating five controls
as migration of every manual draft.

At 23:12 the user clarifies the studio three-quarter views are Prime outfit
auditions, while Deluxe is a consistent bedroom scene. Two new shared Alpha
assemblies now reuse the preservation and pose pieces under `1_Alpha/1_Prime`,
with generated prompts, repository workflows and execution bindings. Old `0d`
IDs remain compatibility pilots; existing frozen batches and outputs are not
renamed. Lifted heels are accepted. The complete continuation is preserved in
the [rendering owner](../superseded-prompts/2026-10-25-reference-rendering.md#oct-26-2312-continuation-finish-the-whole-pipeline).
The 63-job cast sample contains cleanup and both Prime views for 10 Sisters
and 11 Angels; visual acceptance is pending, not inferred from compilation.

The first shared cleanup assembly is now bound in the executable catalogue
and is the default for new cleanup proposals; explicit manual IDs and frozen
runs keep their behavior. Four shared Deluxe cards preserve the manual series'
bedroom/soft-even-light/wide-camera theme using neutral clothed poses, not its
explicit sexual content. An eight-job, two-character sample is prepared to
follow the running cast and intake-source pose comparisons.

### Manual edit inventory disposition (24 source files)

All paths below are under `prompts/_edit/female/`; source text remains in
place. Every source consumes an explicitly chosen photo or selected generated
reference, not identity-core evidence. "Safe slice" means deliberate shared
preservation behavior, **not** verbatim migration or visual acceptance.
The inventory is not completion of per-job physique/hair/wardrobe controls.

| Source filename | Current disposition |
| --- | --- |
| `0_edit_0b_background.txt` | Background safe slice; mixed appearance changes remain excluded from cleanup |
| `0_edit_0b_background_basic.txt` | Shared background-only assembly/binding |
| `0_edit_0b_background_bare.txt` | Real-person clothing removal excluded |
| `0_edit_0b_background_bust.txt` | Appearance-design branch deferred, not a cleanup default |
| `0_edit_0b_background_enhance.txt` | Existing separate Background and Enhance controls; combined preset not yet migrated |
| `0_edit_0b_background_plus.txt` | Mixed appearance/prop changes need independent controls; not blindly injected |
| `0_edit_0c_cleanup.txt` | Manual graph uses safe preservation override; full draft not migrated |
| `0_edit_0c_cleanup_basic.txt` | Shared cleanup safe slice is executable and default for new proposals |
| `0_edit_0c_cleanup_bare.txt` | Real-person clothing removal excluded |
| `0_edit_0c_cleanup_enhance.txt` | Separate Cleanup/Enhance controls available; combined preset remains open |
| `0_edit_0c_cleanup_plus.txt` | Prop-removal intent partly covered by shared basic; mixed appearance directions remain open |
| `0_edit_0d_deluxe_bare.txt` | Explicit content excluded; bedroom/camera theme informs neutral clothed resting slice |
| `0_edit_0d_deluxe_bare_lying.txt` | Explicit content excluded; neutral clothed side-resting slice |
| `0_edit_0d_deluxe_bare_relaxing.txt` | Explicit content excluded; neutral clothed relaxing slice |
| `0_edit_0d_deluxe_bare_resting.txt` | Explicit content excluded; neutral clothed resting slice, not anatomical posing |
| `0_edit_0d_deluxe_bare_sitting.txt` | Explicit content excluded; neutral clothed seated slice |
| `0_edit_0e_enhance.txt` | Conservative shared Enhance safe slice; appearance resets excluded |
| `0_edit_0e_enhance_basic.txt` | Shared conservative enhancement assembly/binding |
| `0_edit_0e_enhance_bare.txt` | Real-person clothing removal excluded |
| `0_edit_0e_enhance_plus.txt` | Appearance-design branch deferred; no hidden preserve/change contradiction |
| `0_edit_0e_enhance_pose.txt` | Pose/enhancement combination remains open; source-preserving control stays separate |
| `0_edit_0f_full.txt` | Full-length clothed extension safe slice; source draft's clothing removal excluded |
| `0_edit_0f_full_bare.txt` | Real-person clothing removal excluded |
| `0_edit_0f_full_bare_pose.txt` | Real-person clothing removal excluded; pose extension is a separate clothed task |

The other seven files in this source directory are Alpha drafts
(`1_prime`, `1a_prime_outfit`, `2_bare`, `2a_bare_figure`, `prime_org`),
mixed `female_anatomy` notes and `naming_workflows` notes. They are not another
seven edit recipes. New clothed Prime outfit controls use source-preserving
policies, rather than importing those drafts' fixed colors or sexual anatomy.

The generic Alpha Female `0c_Cleanup_Basic` slice now flows through the normal
art-data pipeline:

- `edit` is accepted by the card/piece schemas and is in the studio class.
- `art_layout.py` maps its cleanup family to `0_Edit/cleanup` and parses that
  path back to the edit stage.
- `edit-cleanup-human.txt` and the reusable
  `data/art/edits/cleanup/basic.json` keep preservation language in the shared
  template and task-specific positive/negative instructions in data. The
  original manual prompt also requested body, lighting and clothing changes;
  those conflicting directions were deliberately excluded from this
  appearance-preserving cleanup recipe.
- `workspaces.json` routes `edit` to `ST2_Qwen_Edit` with the selected photo as
  input. `comfy_workflows.py` recognizes the stage and generates the repository
  workflow from the canonical `Female_Edit_Cleanup_Basic.txt` prompt.
- The generated workflow is
  `workflows/angel-primes/Female/Female_Qwen_Edit_Cleanup_Basic.json`. It stays
  in the repository only: it was not deployed to a workspace or rendered.

The first generation attempt caught a missing `EDIT_TASK_NEG` value; adding
task-specific negatives to the reusable piece resolved it. The prompt was
regenerated with no unresolved tokens, and the workflow preview showed exactly
one create, no updates. A focused regression test ensures every template token
in this pilot is supplied; `bin/validate.cmd` passed all 811 tests across 29
suites. This closes only P10's first slice; it does not migrate the remaining
manual edit variants, revised Alpha, Studies or later stages.

## Oct 23 input dependency

[Intake preparation](../superseded-library/2026-10-23-image-intake-preparation.md) now precedes
broad library/action testing. Source inventory here can continue, but QP2/QP3
must map immutable raw, conservative prepared/analysis, optional repaired display
and advanced edit outputs explicitly before migrating input roles or retargeting.
Baseline cleanup is not a new `0_Edit` variant. Advanced masked reconstruction,
full-body extension and artistic lighting remain this plan's ComfyUI work,
not mandatory automatic likeness preprocessing. Keep current selected inputs
and `2b` untouched while the upstream recipe is evaluated.

## Review and questions: 2026-10-22 16:21 -05:00

The user's Oct 22 direction replaces the older wait-for-first-shot-winner
approach. Review the manual set now; do not require another P2/P3 comparison
before inventorying it. No current draft is automatically an approved shared
template or a licence to rewrite every identity.

Ask these one at a time before implementing the affected decision:

| ID | Open question | Blocks |
| --- | --- | --- |
| QP1 | Which current variants are ready for migration, versus alternatives/working notes? The source is still evolving. | Final source manifest and first migration batch |
| QP2 | Confirm the remaining `0_Edit` variants and input roles, including the unresolved `0a` placeholder and `Of` versus `0f` Full names. The user corrected Cleanup to `0c_Cleanup` and Angelical to Angelica; `0l_Lighting` is a future placeholder to build during prompt work, not an existing tested prompt. | Schema/layout/role changes |
| QP3 | For each new Prime/Bare variant, does it start from the source photo, an edit output, or the existing Prime? Which face/makeup/skin details must be preserved versus explicitly reset? | Input-role and inheritance mapping |
| QP4 | Which changed labels become canonical token names, aliases, or component slots? A prompt label is not automatically a schema field. | Cross-template token migration |
| QP5 | Which unused AI-generated vocabulary is worth curating now, versus retaining for later? | Anatomy/library expansion, not inventory |
| QP6 | Should the later male/other-family rollout use the same approved order and tokens, or need separate render approval? | Broad rollout only |

No answer is needed to preserve sources and map candidates. Stop and ask if an
answer is needed to change templates/data or retire generated assets safely.
The user's requested `1b` retirement is approved direction, but must follow
verified replacements; `2b` is explicitly untouched.

### Follow-up clarification: Oct 22

The user's naming corrections are in their working note; do not repeat those
as open design questions or modify the manual source to enforce a new scheme.
Lighting remains planned work, not a missing file to invent during this audit.
Preserved verbatim:

<!-- markdownlint-disable MD013 -->
```text
As a side I fixed the 0c_Cleanup and Angelical mis-spelling in the naming_workflows.txt and correct the 0l_Lighting is a placeholder that we'll build new as we do the prompt work.
```
<!-- markdownlint-enable MD013 -->

## Scope and non-goals

Bring reviewed manual prompts from `prompts/_edit/female` into
`data/art/_templates` plus reusable definition JSON and `_sets` assembly cards.
Use the generator, not hand-edited generated outputs. This is a complete
prompt-to-data-to-workflow migration, not a copy of concrete Angelica phrases
into every template or a wholesale import of `female_anatomy.txt`.
Photo-library matching and game/MVP content remain separate plans.

| Decision | Direction |
| --- | --- |
| New stage | Add a real `0_Edit` production stage in `_sets`, with matching template, prompt/workflow naming, input roles and documentation |
| Prime / Bare | Revise the active `1_Alpha/1_Prime` and `1_Alpha/2_Bare` approaches from the selected manual prompts |
| `1b_Experiments` | Retire after new Bare replacements are validated; preserve reversible evidence/assets rather than deleting indiscriminately |
| `2b_Experiments` | Leave cards, templates, outputs and installed workflows unchanged; the user has not revised this work |
| Reuse | One home per fact; use existing pieces or suitable `extends` before adding another nearly identical JSON statement |
| Tags | Reconcile changed manual section labels with existing tokens/components across affected templates |
| Vocabulary | Split mixed statements into their actual data concerns; accept selected useful terms, not an entire AI-generated catalog |
| Preservation | Keep manual text, shots, candidates/finals, seeds/input choices and existing source history until incorporation is verified |
| Approval | Audit first, demonstrate one bounded generated/rendered batch, then obtain acceptance before broader rollout |

## Why the old work still matters

The purpose is reliable likeness and an explicit outcome on cropped originals
with fewer unnecessary edits. Build/pose comes from art data, not accidentally
from the source body. Studies/footwear/layers remain optional diagnostic steps,
not deleted merely because Prime/Bare changes.

Earlier evidence is retained in the
[prompt migration reference](../../../art/prompt-migration-context.md). It includes:
frame retirement; random seeds except chosen finals; input sync independent
of retargeting; FireRed's lack of a separate negative prompt; precise
head-to-toe/feet instructions; explicit removal plus positive outcome;
skin/eye/makeup inheritance; and scoped Angelica render failures.
An earlier universal paragraph order and automatic `FEET` token addition were
proposals, not settled standards. Reconcile them with the tested manual order.
Do not assume gold wording caused the makeup issue or that all new vocabulary
belongs in a hero's permanent identity.

## Work and evidence gates

**Oct 25 overnight clarification:** both manual `zz_shots/0_Edit` and
`zz_shots/1_Alpha` are the test bed to bring back into this normal data-driven
system. A temporary hard-coded API pilot does not complete P4/P5 or authorize
copying manual prompts forever. Rationalize tags, reusable definitions and
sequence for Prime/Bare, then apply demonstrated structural lessons to Studies
and later phases. Execution/Gallery work can progress independently but must
consume the same accepted generated recipes.

- **P1 [closed 2026-12-03 by user decision; manual draft migration complete, not implemented as written]** Snapshot the selected manual files and record hashes,
  intent, tested status, labels, input/output role, engine and source notes.
  Include naming/workflow notes; flag contradictory text and duplicates.
  The current source directory may change during the audit: re-read before
  each migration and never delete the user's working files.
- **P2 [closed 2026-12-03 by user decision; manual draft migration complete, not implemented as written]** Resolve QP1-QP4 one at a time. Produce a source-line
  to existing/new token, component, identity field or template-static-text map.
  Separate visible labels from machine tokens and field names. Identify all
  existing consumers before aliases/renames; do not require data duplication.
- **P3 [closed 2026-12-03 by user decision; manual draft migration complete, not implemented as written]** Rationalize selected anatomy/vocabulary with existing art
  definitions: body versus pose, complexion versus skin finish, facial
  structure versus expression, hair color/texture versus style, camera versus
  lighting/background, clothing versus material, eyes/gaze and makeup.
  Split compound statements where reusable concerns differ. Audit all current
  hero skin-tone wording; report neutral alternatives without bulk identity
  changes. Decide whether a curated vocabulary reference is useful.
- **P4 [done; delivered by earlier slices]** Define `0_Edit` stage/schema/layout and supported variants,
  assembly JSON, reusable pieces and template tokens in contract-first order.
  Update generator defaults, template lookup, scaffolds, denoise/header
  resolution, workflow role/name mapping, sync/deploy and finals/status/queue
  consumers. Avoid mistaking a folder name for an existing JSON `stage`.
- **P5 [done; delivered by earlier slices]** Implement one agreed `0_Edit` plus Prime/Bare pilot using
  selected manual references. Preserve the intended prompt section order and
  deduplicate statements through reusable data; explicitly test per-stage
  keep/reset semantics and FireRed lock behavior where applicable.
- **P6 [dropped 2026-12-03 by user decision; pilot superseded]** Render/review the pilot with the agreed source images
  and engines (Angelica, alpha/female, Drakness as appropriate). Record seed,
  input, denoise and prompt version; judge likeness, framing, intended body,
  skin, makeup/accessories and outcome separately before approving rollout.
- **P7 [done; delivered by earlier slices]** Write the accepted prompt standard and recurring audit
  checklist, then migrate approved template families/identities incrementally.
  Verify token resolution, component inheritance and all unrelated outputs by
  bytes. Validate schemas/data, generators and workflow tests through supported
  launchers; exercise preview before generation/deployment.
- **P8 [done; delivered by earlier slices]** After replacements pass, retire `1b_Experiments` across
  cards, templates only if unused, scaffolds, prompts, generated workflows,
  comparisons and installed copies with caller/reference inventory and
  recovery. Preserve hand-tuned `zz_` work. Assert `2b_Experiments` unchanged.
- **P9 [transferred 2026-12-03 to WFP5]** Refresh tutorials, art structure/template references,
  help and selected downstream input roles. Confirm whether old alternate
  Prime-B work is fully obsolete; do not silently replace old input picks.
- **P22 [formerly P10; closed 2026-12-03 by user decision; prompts/_edit stays in place]** Archive the manual source directory only after every
  selected statement is verified incorporated or explicitly retained/deferred,
  and the user confirms the working batch is no longer needed.

## Source task/context transfer ledger

Transferred tasks remain unfinished unless explicitly superseded below.

| Source plan / item | Current home or disposition |
| --- | --- |
| Oct 11 first-shot E6 | P1/P5/P6: replacement validation; not another required old P2/P3 bakeoff |
| Oct 11 first-shot E7 | P8/P9: retire `1b` after replacement, not promote a guessed winner |
| Oct 12 Prime T2, T9 | P2/P4/P5/P7: re-evaluate proposed order/feet tokens against new manual approach |
| Oct 12 Prime T4 | P5/P6: FireRed lock comparison, only shorten if validated |
| Oct 12 Prime T5, T6 | Finals plan I1/I2: current missing inputs and male source choices |
| Oct 12 Prime T7 | Finals plan I3: install-only videos/sample inputs/refresh decision |
| Oct 12 Prime L4, L7 | Library upkeep U3/U4: derived-output refresh and near duplicates |
| Oct 12 Prime T11 | P9: explicit alternate Prime-B disposition |
| Oct 12 standards T0, S0 | P1/P2/P5/P6: inventory and decide using current manual evidence |
| Oct 12 standards S1, S2, S3 | P3/P7: written standard, template/skin/inheritance audit and user batch choice |
| Oct 12 standards S4, S7, S8 | P5/P6/P7: small approved tested batches and byte preservation |
| Oct 12 standards S5, S6, S9 | P3/P7: selected vocabulary mapping and recurring audit |
| Oct 15 six open items, in order | P1, P2/P3, P5-P7, layout L10 + tooling D10, P22 (manual-source retirement; formerly P10), P3 |

Prior exact user discussions and historical execution logs remain preserved
in their retired source records. All current constraints and unfinished
decisions needed for this migration have live homes above and in the context
reference. Archival of old plans is not completion of this migration.

## Raw user direction: Oct 25, 21:36 -05:00

Coverage: the Sovereign Females pilot section above refines P1/P2/P4/P6/P7:
inventory manual work, implement one formal stage contract, prove a bounded
generated batch, then roll accepted recipes out incrementally. Rendering owns
execution; intake acceptance remains independent.

<!-- markdownlint-disable MD013 -->
```text
Maybe this is the workspace we use to incorporate the 0_Edit as the formal beginning of the 0_Edit that will get pushed out into all the other workspaces over time as well... that's a decent thought - much like a how we're using the sandbox to test the image processing updates.
```
<!-- markdownlint-enable MD013 -->

## Raw user direction: overnight four-track clarification

Coverage: P1-P9 retain data-driven `0_Edit` and revised Alpha ownership;
the rendering plan owns dynamic execution/Gallery integration and the intake
plan owns processing. A hard-coded proof is not a replacement for this migration.

<!-- markdownlint-disable MD013 -->
```text
Ideally the 0_Edit workflows do support the same template and .json driven generation of the files and we're going to bring back the zz_shots 1_Alpha to replace our existing 1_Alpha prompts - but it needs the rationalization of the tags and etc... that we did documentin a plan.  Just want to make sure you know that my zz_shots/0_Edit and 1_Alpha are a manual test bed for what I want to bring back to our normal data driven generation - so we'd just have more generic .json files that aligned to the 0_Edit phase and 1_Alpha is more an example of the restructing of sequence and what tags are reall needed to get to the 1_Prime and 2_Bare images.  Hope this all makes sense as we're basically juggling 3 balls right now with 1) image intake/likeness processing 2) ComfyUI integration for dynamic and automatic workflow execution 3) adding 0_Edit phase and fixing 1_Alpha (and using lessons learned to adjust 2_Study and all phases for template structure) and 4) Building the GUI with so much more functionality to be the one-stop-shop for triggering the CLI and automation.  So I guess that 4 balls - lol!
```
<!-- markdownlint-enable MD013 -->

## Raw user direction: Oct 22, 16:21 -05:00

<!-- markdownlint-disable MD013 -->
```text
I do want to cover the entire docs/plans and I do want to archive plans in this iteration.  I am fine leaving plans that are active that make sense if they aren't superceeded by other newer plans - but Ideally we work through all the plans and If you have questions on the prompt/template work we started with, stop and ask me about it.  I do have those manual prompts I have worked on in the prompts\_edit\female and need to be brought back into the data/art/_templates library, with proper tokens added and the data/art .json files created to align with them based on the manual prompts.  We may need to create/update more reusable data/art .json files so we aren't duplicating the statements anywhere.  I ended up modifying my "tag" names for a few from the current templates - so we'll need to rationalize those updates across existing templates as well to reduce data redundancy in the data/art .json files that fill in the details of the prompts through the generation process.  There will be a new 0_Edit phase to the data/art/_sets and I do have updates that will change the existing 1_Alpha/1_Prime and 1_Alpha/2_Bare approaches we do use.  The 1b_Experiments can go away now as the new 2_Bare prompts should be able to replace them.  We'll leave the 2b_Experiments alone for now as I haven't worked on them.  I also have a more extensive C:\Soverign-Territories\soverign-territories\prompts\_edit\female\female_anatomy.txt we'll need to rationalize as well and bring back into the data/art for reusable .json that can feed into the images.  I didn't use many of them - but used AI to generate that entire set.  It does not align with our existing tokens and sometimes combines what we see as multiple art .json files into a single statement.  So that's a bit more extensive work - but it's all part of the prompting work I was doing to address the 1_Alpha prompts for ComfyUI in our generation process.  Does this all make sense?  Can you do it all at ones or do we need to work backwards from today and eventually get back to the 10-09 plans.  What makes most rationale sense to get entire coverage so that by tomorrow we have a refined, updates and accurate set of plans.  Any open questions about plans you can capture in a dated block at the top and we can then work through those one-by-one for any plans you do not archive.  That way we can clean-up our work so that I don't feel like we have so many loose ends and conflicting plans.
```
<!-- markdownlint-enable MD013 -->

## Oct 27 chat direction (verbatim)

Source: chat, Oct 27, 11:05 -05:00. Coverage: intake I30-I37 owns the
feedback examples, P14-P16 prompt fidelity/data reconciliation, P17 the
generic Female move, rendering R44 category-aligned dynamic paths, and
the updated recap/index preserve remaining work and immediate priorities.

<!-- markdownlint-disable MD013 -->
```text
I wrote up an initial review after looking at all the angels pictures - and some of the potentials.  I have a lot of feedback, but centers on a few themes.  Please read this and let come up with a plan for what to do about these and try to work on with the cropping, erasing, cropping and framing.  For the most part things are great - but a few comments in all of this will help find tune this and re-running specific examples I called out will help see it's working along with a sampling of other images to make sure we don't break what "was" working trying to tune the process.  Please read this .md file and update existing plans with this feedback and add more items and work to do in those plans.  I don't think we need a new plan or design document, but need to alter existing ones with this feedback and changes we propose.  Think deeply and also make sure everything else we are working on that remains is properly open in the plan and the recap calls out some critical next steps.  At this point, I am going back to the beginning and working those aspects - hoever I want to ensure that all of my templates for C:\Soverign-Territories\soverign-territories\prompts\_edit\female are brought back into the art libraries properly.  What you ahve been sending to comfyui in the workflows does not match my templates exactly - however you did find a new 3/4 pose that I liked during the process, but we need to ensure that we reconcile the tags that I am using vs. existing tags or scheme for the templates so we don't end up having a .json file for a person/angel/model/etc... with redundancy.  So this work needs to be reflected in the C:\Soverign-Territories\soverign-territories\docs\plans\2026-10-22-manual-prompts-to-art-library.md as to how my specific text and instructions need to help drive re-alignment of all the templates in terms of what I called out in what order and where the bust/body are used along with all the features of a person.  That way, it's not just generic, but pulls in the data about the person proprely.  I know I used a few different terms to specifically call out the body pieces instead of a generic block because it was critical to how it worked.  I worked with AI to come up with those manual prompts and what is there should be transposed into the templates and .json files.  Lastly - now tha we have a Soverign Females workspace - we should move the C:\Soverign-Territories\soverign-territories\data\art\_sets\angel-primes\alpha\female into the C:\Soverign-Territories\soverign-territories\data\art\_sets\soverign-females\female as the "test bed" for automating the generation of images as part of the art intake process.  That would be the skeletal set of workflows and then we can add in the dynamic creation of the angels, models, prospects, potentials as we been - but instead of putting them into Reference/[person name] we should honor the categorization of them under Models/[person name], Angels/[perrson name], Prospects/, Various/, etc...  I love the way the automation into ComfyUI is working - but we need to make some adjustments to the content of the prompts and I am ok with A/B testing with the prompts - but I want more strict adherence to the contents of my prompts and how they are written when we bring them back into the automation and art libraries.  Does this all make sense as well as the feedback docum,ent?
```
<!-- markdownlint-enable MD013 -->


## Oct 30 source snapshot: edit_and_prime_templates.md

Source: `feedback/edit_and_prime_templates.md`. Coverage: P14-P16. SHA-256: `9d9bf04b1b62bc249aa31ae028058ac82a0be4aba372b32ab72121ff22c65371`.
Captured for planning; open tasks are not implementation acceptance.

<!-- markdownlint-disable MD013 MD009 -->
````text
Just a reminder note that we need to bring back all the 0_Edit and 1_Prime work that was manually written and rationalize that back into the data/art pipeline, ensuring that it is properly integrated and utilized for future processing and organization.

We did write up most of that already, but when we get to that point we just need to re-review things to ensure the plan lays things out and we can test each of the workflows one-by-one to ensure that things work as consistent for the generated workflows as they did when I was running them with the manual prompts.

We might ahve some refinement in the way we structure and integrate the manual prompts into the automated workflows, ensuring that any nuances captured manually are not lost in the transition.  Some descriptions will need to adapt carefully into the data/art .json files and the templates will need the proper tags for accurate processing and organization.

I'll also want to review the generation code to make sure that adding these new workflows does not break existing functionality but we may need to bring some of the best practices of items in the prompts into existing workflows to declare camera settings, lighting conditions, and other relevant parameters accurately.

Additionally, we should document any changes made during this integration process to maintain a clear record of how manual prompts have been adapted and incorporated into the automated workflows. This will help future developers understand the rationale behind certain decisions and ensure consistency across the project.

This may happen in the future so we need to understand what our steps are to do this and ensure that our generation process isn't a complete mess after we do so.
````
<!-- markdownlint-enable MD013 MD009 -->

## Nov 2 chat direction (verbatim)

Coverage: commit `prompts/_edit/deluxe` -> committed Nov 2; experimental
poses kept separate and not for the entire pipeline -> the Nov 2 note
(outside the P14 ledger and generation); how to handle them -> P18.

<!-- markdownlint-disable MD013 -->
````text
You can commit the _edit/deluxe - they are more experimental with poses but I kept them separate from the other ones as they aren't really intended for the entire pipeline and only for more experimental work.  So we'll need to sort that out in how we can do that.
````
<!-- markdownlint-enable MD013 -->

## Nov 3 source: sovereign_females_workspace.md (verbatim)

Coverage: a Sovereign Females workspace with prompts, templates and drafts that
does not conflict with the pipeline -> P20; deciding which ComfyUI workflows go
into which workspace, through `workspaces.json` -> P20; generic Sovereign
Females/Males, with the generic female/male leaving Angel Primes -> P19/P20;
reset its workflows and generalise the `Angelica` `zz_shots` names -> P20;
ask questions where older docs, flows or `_sets` conflict -> P19; drop old
`bare`/Prime items the new prompts replace -> P19/P8; manual prompt ordering of
pose, background, camera and details, possibly for all templates -> P21/P7.

<!-- markdownlint-disable MD013 -->
````text
I've realized that within the workspace generation and comfy ui flows that we need to build out what will be for the sovereign females workspace specifically, ensuring that all prompts, templates, and experimental drafts are properly integrated and managed without conflicting with the existing pipeline.

We can use that workspace when working on bringing back the templates and I think what we'll want to do is plan out a way where we are conditionally deciding which comfy ui workflows go into which workspaces, since we do have quite a few and the number of generated workflows is large - but at the end of the day, we need what we need in order to generate the proper art for our selected angels, sisters, demons, etc... 

But we can have something like sovereign females that is more generic and then remove the generic female and male from the angel primes and only use a sovereign females, sovereign males and other workspaces for the experimental type work.  That way each workspace becomes clean with only what it needs for the scope of that workspace.

Soverign Females exists, but the workflows there need to be reset and the zz_shots still use Angelica in the name - even though that's not what they are intended for.  So we'd want to generalize the filenames as I took some short-cuts in naming things just to save time.

So you might need to ask me questions about how we want things organized in order to get it to a point where the generation process puts the right things into the various workspaces we do have already.  Some of this is done, but not all of it is handled in the workspaces.json file.

So, when we get to this point - we'll include this in the template and workspaces work we need to do so I can stop having my own experimental prompts and actually use the generation flow.

Also - to be clear, the bare examples are there to address the issues we did have a long time ago with how the existing templates for Prime and Bare were setup and we can get rid of some of the items that we no longer need in favor of the new prompts.

One lesson learned is that certain items need to be ordered in the manner that I have the manual prompts setup vs. our older templates in how things were working.  That might also apply to ALL our templates in terms of the priority of how the pose, background, camera and other details are provided.

Hope this helps and please make sure to ask me questions where we have conflicts in older docs, existing generation flows, _sets or whatever questions you do have.
````
<!-- markdownlint-enable MD013 -->

## Nov 23 machine split and workflow direction - verbatim chat

Coverage: machine ownership and deferred library decisions -> the
[Harbor handoff](../../../handoffs/_archive/superseded/2026-11-23-library-studio-planning/README.md);
Beacon's bounded workflow-planning lane -> spine WF1 and the Nov 23
companion section above. Implementation remains in its existing owners.

<!-- markdownlint-disable MD013 -->
````text
In terms of Likeness work - a) that's all going to happen with Harbor now as we did the hand-off for that and we'll just run things on this machine if Harbor requests it directly and we'll address the grouping in the 275 photos on his machine and he may ask you to validate some things.    b) Harbor will also work on the named folders implementation and all the things related to the plans we drafted.  c) Plans - we should resolve any open issues or questions or document that Harbor will need to address them when he started up that work.  d) I am trying to reduce the dual-work between machines until Harbor requests something specific and spend our time here fleshing out plans and other work we need to do.  So given that - what do we need to do here.

Let's try to close out the planning work and we can defer many questions to Harbor to clarify during the next phase of planning as long as we're giving him a direct and explicit hand-off on the planning, even for studio and gallery work.  Ideally - at this point we can transition anything related to likeness, gallery, studio, intake and processing the images to Harbor.  What I'd like to focus on here is the actual work for the generation of workflows and getting back to fixing the 1_Prime and 2_Bare existing templates based on my 0_Edit work I did start ... but I have even more refined edit prompts that I need to sort out first.  But the integration into ComfyUI and how that all works, my art templates and how we can generate images for the Models, Prospects and Potentials without having pre-generate workflows for each and every one is something I want to think about here.  Does that make sense in the split between the two machines and their purpose now.  So you - Beacon - are my beacon of hope in terms of the integration to ComfyUI workflows and assuming we get the likeness/gallery work all sorted out you can pickup on those aspects of generating workflows statically for high level card art categories (Angels/Sisters/Bound/Dragons, etc...) and dynamically for lower level card art (Models/Prospects/Potentials)  Basically the work might align to how we planned studios where the Apex is both static and dynamic workflows, Forge and Lab maybe have some static for 0_Edit, 1_Prime, 2_Bare but not higher level art defined as well as dynamic based on whatever image I want to fire.  I'll also want to support custom prompts and eventually eliminate the zz_shots and incorporate that into a better approach.  There's a lot of changes I think I'll need in terms of workflow generation both static and dynamic that we can focus on here.
````
<!-- markdownlint-enable MD013 -->

## Nov 23 source reset and phase Q&A - verbatim chat

Coverage: source readiness, revised migration and fidelity -> P13-P16;
phase/selection and chosen output -> P11/P12 and rendering R16/R44;
workspace defaults, custom workflows and `zz_shots` -> P17/P19/P20;
Gallery, identity metadata and viewer behavior -> Harbor's existing owners.
These requests do not complete the tasks or authorize execution.

<!-- markdownlint-disable MD013 -->
````text
I would choose an image from a gallery, by default it would use the gallery_944x1104 and I could chose the head or chest version if I wanted.  Then I'd need to decide which workflows to use (we can get into details later) as I might want to trigger multiple workflows.  We need to decide on the proper directory naming for how things do actually work as the initial testing we did wasn't what I wanted - so there is design work on that.  But assuming we get that sorted out, the workflows would be triggered - either using dynamic or static versions based on art.  It's sorta complicated in terms of how I first need to take the 944x1104 images and process them in 0_Edit, 1_Prime and 2_Studies - which we may need to adjust as we bring in 0_Edit officially.  Basically, all the 0_Edit prompts are defined to take in the images in the gallery which have backgrounds, people holding mugs, cups, purses, etc..., some images get expaned to full scenes with background, others change poses, outfits and such.   0_Edit is where I figured out how to take those images and get them ready.  There's a bit of work we need to do to sort out how 0_Edit, 1_Prime and 2_Studies may actually work to get better quality images through those initial phases to send into the next set of 3_xxxx, 4_xxxx phases.  Basically we need to revisit that so both the static and dynamic workflows will run the way I want.  So stepping back - we need to sort out how 0_Edit, 1_Prime and 2_Studies all work - given how things have progressed in the work I did with 0_Edit.  I would also say the initial work done to create 0_Edit did not achieve my goals and needs to be reset - but I need to get my manual prompts finalized in my workspace and THEN we can re-do all that.  Does this make sense.  We're not quite ready for the entire plan - but we do need to ensure we get the right focus on the setup of those 0, 1 and 2 phases of the process.

In an ideal world, the prompts in 1_Alpha could accomplish what happens in 0_Edit - in terms of being able to generate the images without having to go through a 0_Edit series of prompts.  But it may turn out that it's more efficient to use a 0_Edit, get one that is cleaner and send that into the 1_Alpha (which I realized I called 1_Prime before, but it's actually 1_Alpha/1_Prime and 1_Alpha/2_Bare and a few others).  Basically, there is some overlap between 0_Edit and what 1_Alpha is doing and I need to sort that out.  Meaning, if I can take an image from the gallery and generate the 1_Alpha images directly without having to go through an 0_Edit and we can get the proper poses from there - that's the most important.  0_Edit is there for me to take in images and try to see which of the ones in the gallery I like - BEFORE - I would send into 1_Alpha for "official" generation.  The 2_Studies also share some of what 0_Edit is doing in terms of hair, poses, head shots, and such.  So, first step is to settle on how those actually all work together and flow.  The important part is that in the existing 1_Alpha and 2_Studies we were taking in images from the gallery directly, with background, varying poses, sometimes head shots, etc... and the results did not always work to produce the images where it's trying to includes all the character specific traits in terms of hair color, makeup, figure as well as trying to extend the image, clean-up background, remove clothing so it doesn't bleed through etc... that's why I created 0_Edit and it has a series of sub-stages focused on testing all aspects - but it's general and uses existing outfit, hair color, etc... and doesn't apply the actual art specific changes.  Does this make sense - I'm sure it's somewhat confusing as it's also confusing to me and that's what we need to get sorted out.  BUT, I also need to go back to where I am working on all the 0_Edit workflow, get that cleaned up and then figure out how to bring all that back, deal with some of the legacy zz_Shots work and get to a point where it makes clear sense in what we're doing for 0_Edit "officially".

The 1_Prime should generate the image in a specific set of poses with all the art modifications.  This includes both the character specific bikini as well as bare and we'd want a series of poses.  Right now it's just A pose based, but I feel like it might need more - but that's  what we'll sort out.  The concept is that the character is in a studio background, proper lighting, we apply all the attributes/art to the incoming image (whether direct form the gallery - preferred - OR from the 0_Edit phase where we need to extend the background, remove the background, remove complex clothing, extend the entire image, etc...)  So the outcome of the 1_Alpha phase is we can pick the image(s) that we expect to use in the future phases where we apply more art (outfits, background, poses, weapons, magic effects, scenes, etc...).  Taking a gallery image into the more complex stages where we have so much more art was bleeding through existing background, objects in hands, making it difficult for poses, and not applying the hair color, body traits, eye color, etc... because the prompts were too much for the AI models to handle.  So that's how the 1_Alpha are targeted.

Some of the prompts have that context at the top of the templates, for example - C:\Soverign-Territories\soverign-territories\data\art\_templates\heroes\4_Wardrobe\armor-human.txt - expects an me to chose an A Pose in a bikini and it doesn't have all the prompts to deal with existing changes to background, clothing, etc.. so if I send in an image from the gallery, existing clothing, backgrounds, etc... bleed through into the generated image and not allowing it to fully render based on the art specifications. There is an existing documented approach - which needs to be revised based on this conversation and we can then finalize on how it SHOULD all work together.  When we're done with this Q&A let's re-review what we decided on and then what I need to get ready in the 0_Edit and 1_Prime workflows that I manually updated.  I'll get things cleaned up and ready.  Right now they are on the other machine in a secure location - so we'll need to discuss how I share them with you and whether you want the workflow.json or I need to pull out the prompt specifically.  Ideally, I can just get the workflow.json files copied over to a workspace on this machine for you to read and then we can remove a bunch of stuff I manually have been storing in git.

It should be focused on the 1_Alpha inputs and it's the optional area where I can play around with the 1_Alpha images to see which one I would prefer to pass into the next phases - or even choose some from 2_Studies to send in.

In an ideal world - 1_Alpha should be able to take a gallery image and generate the proper bikini and bare images.  BUT if I am having problems getting all the art specifications to apply due to what the gallery image is (which happens often with certain gallery images) I would first need to run through 0_Edit to get an image I like and pass that into 1_Alpha so it's focus is on forming the character properly with all the traits, pose and such.  So - it all depends on what the gallery image actually is.  Make sense?

Ideally each 0_Edit works indepently of the others - however, I did experiment with some 0_Edits that might just have a very simple prompt to take a previous 0_Edit and fix up one or two things - but those are more like custom/image specific prompts - maybe it's a final push to adjust the pose, remove a object in a hand that wasn't covered in the normal edit, adjust the skin tone, etc... I don't want to always have to go from edit-to-edit-to-edit and then finally to alpha.  But it all depends on what the output is from each run.  Sometimes I can run the 0_Edit 20 times and get one that is perfect.  Other times, I have one that's ALMOST perfect and it just needs a small edit before it's ready.  Other times, I might be able to just pass it to 1_Alpha and it does the final adjustments - that's all experimentation I need to do as I work on generating images.

It could be a combination of both.  Maybe I end up with a few standard edit prompts that are used to do final clean-up or maybe I need custom prompts, which I could do specifically in the ComfyUI and pull them back for that character.  It all depends on which workspace I am working in and whether or not it's a chosen character or a lower level card I am working on - but that's the complexity of the various comfyui workspaces we'll define and get setup as well.  Sorry for bleeding in more information, but the entire workflow process will work across multiple workspaces and each workspace has a defined purpose and the workflows in that workspace will differ as well.  But the general phases are important to understand.

Yes, we'd default to the golden image - but ultimately, I want to be able to bring back specific generated images into the image library under the Generated folder (with proper names and sub-folders as well) and be able to choose that one for specifc workflows.  So, really every workflow could have it's own specific workflow image and not just the golden.  I'd always first try the golden one, but if the output struggles to get what I want, then I might go back and pick a different one.  In the ideal world - the 1_Prime IS the golden image of that character, but sometimes I may need to pick a different one than the golden one.

What I have found is that using the bare image produces the best layers, wardrobe, scene, etc... why, because even with just a bikini - the bikini actually bleeds through into an outfit, like a backless dress, celestial armor, or other scenes - so it's actually the alpha bare that tends to get the best cards.

I need to pick the ones that would come back directly - because many generated aren't what I am looking for and if I generate 20, I may only get 1 that I really like so no need to bring them all back.  I might want a viewer to view them all and choose from there - instead of having to look at the filesystem version of the images and choose.  But I don't want to clutter the actual gallery with a bunch of copies of images I would just delete in ComfyUI output.

Yes, the 3_Layers are for me to be testing an image as well - but I think in most cases - I will generate several of them and possibly use them in the next phase of images.  Again, it all depends on whether the standard bare image works or I need to apply something in the studies or layer to use in the 4_ and beyond phases.

For the workspaces that don't have a defined character it would preserve their character so in the art it would say things like "same color hair", "same color eyes", etc.. but we may apply a standard bust or other figure adaptations that are more generic.  Once it's assigned to a character/card, then it'll have more explicit adaptations and we'd end up re-generating images.  I think that answers the question properly.

I'd want a default one for the workspace as a whole, but we should have all of those definitions available in case we want to adjust for a specific identity.  Meaning, maybe the identity I am working on needs longer and more slender legs than what we define and the general workspace definition isn't getting what I want.  But for the most part, I expect the general definitions per workspace are good enough for those identities - until they are assigned to a card.

I would actually probably assign it to the identity permantly - since we are keeping track of all of them already.  So if the identity needs an eye color change, hair color change, figure change - I could do that ahead of assigning to a card and would want that to carry forward into the art definition.  So, we can keep that outside of git - until I assign to a card and then it's part of data/art definitions for a character.  So we'd keep that in definitions on the B: drive where we have the galleries - and only get into the git repo when it's a character for a card.

It can be any of the attributes in the existing data/art schema that we can specify already.  We can get into the details of that when we are closer to the actual implementation - because I don't expect to apply ALL of those until I assign it to a card.  It would mainly be some very specific things I want to adjust ahead of assigning to a card.  I'm just trying to avoid assigning it to a card just to see if adjusting those work out.

By default, probably choose all poses but in some cases, just select the ones I want.  We can get more into that later as well - but it might be that I setup some collections of workflows to pick from so it's not always choosing them one-by-one if I don't want all.  But that'll probably be more clear when we define just how many workflows we have in 1_Alpha to run.

Yes - that's the basic concept.  At some point, I'd actually want everything to be dynamic - unless I am wanting to work in Comfy UI directly.  The main reason is that with dynamic we can adjust the output filename to include things like photo_id as part of the filename - so then I can track a generated image back to the actual original image that I am using.  In current state, I don't actually always remember which image was used to generate another image - and for what I have been doing that's fine.  But, it's easier to work in Comfy UI since it tiggers a batch of workflows easily and allow me freedom to see what's happening - adjust the prompt manually to see if we can improve things.  But long term that's not what I want.  Make sense?

If we track history separately, that's fine to keep track of the series of images used - as long as it's not overly complicated.

Just let me go ahead - sometimes it might be on purpose.  So not trying to overly complicate how things will be working - it's all based on what I see in the rendered output anyway.

I think I want to shift my focus into getting the 0_Edit and 1_Alpha workflows, prompts and any required art .json files re-aligned so they work.  Then we can move onto other more complex things.  So, one of my key steps is to step out of VS Code - go back to my 0_Edit and the 1_Alpha versions I did create and look at how we pull those back, create proper templates and art .json files to replicate what I am doing there.  We'll then re-generate all the statics workflows with the new 0_Edit and revised 1_Alpha workflows and we can then work more on these items.

With all this information, we need to update docs/plans and possible create a new ones and sunset old ones if needed so we have a clear set of prioirities related to the workflows and next steps.  I have the one we started for bringing things back - but as I mentioned at the start, we need to start that over as I totally revamped what I had for 0_Edit on the new machine once I could generate images faster and see how I needed to evolve things.  When I get the ComfyUI workspace setup on this machine and can point you there we can deal with how to bring them back.  Then we can deal with things like the "custom" workflows and sunset/remove the zz_Shots approach and come up with a better way to bring them back into the data/art templates, sets, .json instead of me writing the zz_shots they I was doing before.  But the zz_shots provided the way for me to bring custom prompts back for Copilot to analyze and then generate templates and art based on those.  So me manually writing prompts will still have a purpose - I just want it more incorporated into the actual phases instead of what was happening.  Does this all make sense?

Please pull, get the upstream - maybe harbor answered your question, maybe not - then you can commit all our work and push.  Then tomorrow I'll get the workspaces setup with what I consider the "latest version" of my 0_Edit and 1_Alpha workflows I curated by hand and we can figure out how to bring them back into the data/art properly - updating existing templates, adding more _sets and .json files to support them.  Then we can re-generate workflows and publish for Drakness as a starting point for me to verify.  Does that make sense in the concrete and immediate next steps for both you and me.
````
<!-- markdownlint-enable MD013 -->

## Nov 24 source comparison and no-removal direction - verbatim chat

Coverage: workflow-specific data, ordered mappings, reusable pieces and
excluded/adapted clauses -> P13-P16/P21 and the Nov 24 section; Prime
outfits and Bench/Studies mapping -> P14/P15/P21; naming and consumers ->
P17/P19/P20; target and acceptance -> P6/P17 and rendering R16/R44.
No-removal applies to this round; later cleanup remains separately gated.

<!-- markdownlint-disable MD013 -->
````text
replace

remove-except-jewelry

Make lighting configurable data, but default to the neutral studio lighting.  Basically the items in the template like even the statement about background should be .json data with defaults matching my items.  Anything that is a "tag" type item is intended to have a .json element and not be hard-coded into the template.  That's more like what the existing items are for other template and we want to align on that as much as we can data-drive things.  Certain parts of the prompts can exist in the template that don't make sense to data drive - so if I do want to adjust things, I can use same template - the art can reference a different .json file for lighting, background, how to handle removing accessories vs. jewelry - all of those should be a series of .json files so that across the various 0_Edit templates we can re-use those.  Basically, that's the key part of this is making sure the resulting template is as data driven as possible because I can then create different _sets for these various edits - basically, I feel like we only have a couple templates and for the difference between the background and the cleanup and enhance is what .json data/art files we reference for the various effects, camera expansion, position, extending to get full body.  So even "wearing" should be data driven so we can control things like altering the outfit to be more contoured, or same as existing or a gown or whatever.  That make sense in what I want to accomplish?

preserve-adapt-hands

If we have a hero then it's the hero's data, if it's just in a general set, then we'd specify the data to "same as existing" or whatever makes sense.  Either way, it's still a data driven.  So basically we need a full set of .json files for all various attributes that indicate the proper text so that the generated workflow aligns to either a character or a general female, male or creature.  Much of the text is oriented towards using data about females - but we'll add in the male data pieces when we get to those characters and generating the art for them.

What did I specify in the prompt already - we'd want to align to that as some other clean-up ones do different things with the clothing, so we need the .json files for each of those workflows to help define how to keep it.  Sometimes we remove jackets, crop tops, and such to get a more contoured outfit.  Othertimes, I might just keep it the same.

Other clean-up workflows adapt things - so you really need to look at all the cleanup flows (and you can ignore bare for now) in order to see how a single template should be able to be used for them all and how we need to data drive them.  Even for a hero, the outfit would be define in a set and defaults for 0_Edit are normally about keeping and adapting the outfit and not replacing it with a completely art defined version - however that could be possible if I define a set that would do that instead of just focusing on cleaning up the existing image and adapting it.  Basically the 0_Edit isn't trying for apply armor or make drastic changes - it's focused on trying to get that image to a point where it can be fed into 1_Alpha if we're having issues in 1_Alpha with the raw original due to background noise, objects in hands, etc... that way we don't need 1_Alpha to try to express all those things as well as the other things it's trying to do.  Generally, I'm not even adjusting hair color, eye color for a hero by default - that's in 0e_Enhance workflows - so I can see at that point how the hero's hair color looks.  The cleanup should actually default to keeping the same things.  So when it comes to what are the values in the .json for the 0_Edit workflows - the defaults should align to how I specify them - if the existing workflow calls for keeping things same or slightly adapting same - that's the .json text I want to feed in there.  If it has some direct override, then we'd look at driving that from hero's data - like the Bust should always bring in the hero's data so we can see how that works, but many cases, keeping the hair, eye color of the original is fine for that workflow.  So for each existing workflow, that's the analysis needed and that should answer all the questions about what to do - the workflow already gives the direction of what I want.  Then you can see what is difference for each of the 0x_ series and their purpose.  It's basically trying things out at the very beginning of the process to see if an gallery image is suitable for 1_Alpha or fixing things up to send that edited version into 1_Alpha.

You can adapt the explict language to non-explict if possible or remove those pieces.  There might already be some exising .json data files for various things like that already defined based on the previous work for 0_Edit, but we need to re-do all that and make sure we get the sub-directories named properly when generating a set as well.  What I see existing doesnt include the 0c_Cleanup it just called it cleanup - same for all the items.  I'd also want to confirm whether we can use the same template for 0b_Background, 0e_Enhance, etc... or how do we do that.  I don't want to create duplicate .json data if we already have ones - but we also need to see if the wording in existing should change based on what is currently in the workflows.  The wording in how things were remove, kept, altered is what actually matters as well as the sequence they appear in the final prompt.  I apologize if any explicit items remained, I did attempt to remove what I saw - but it was manual and I might have missed some sections.

For any others that don't include bare - if they referenced removing clothing, it was because they were applying other clothing and needed some sort of "kick" to the model to ensure it wouldn't leave things behind.  Does that make sense in the purpose and intent - so don't just look at the wording, it's more about what is the purpose of that workflow. We can attempt other ways to tell the model to ensure that it the outcome only has the desired outfit and not residual from the original image.

Yes, and to be clear again about the intent for bare and our experimentation that already exists, is to get to a clean image that can be clothed - it's not about generating explicit images, so even with bare we might be able to figure out how we can reconcile the intent of what is happening, as we were already doing that in the existing ones in 1_Alpha.  I understand your concerns and they are genuine - so what I'm really focused on is making sure that in final art or places where we're trying to get a new outfit that we don't bleed the original jackets, dresses, purses, shoes, pants, etc... even the bikini a-pose bleeds things in which is why the bare variations were created in the first place.  So, if we can get the wording right in all the .json files and it's not calling out explicit details but we achieve the goal of how we're building the library of images, then things will work out in the end for the final art.  0_Edit is a way to prove those things work instead of getting to final art and then struggling to make things work.  If you look at 1_Alpha I have a bunch of prime flows to apply clothing, but they also indicate remove the clothing in one place and then define the wearing later.  But if we figure out the right way to build the templates with proper wording in each place we can get the desired goal.  I'm not sure if I want all those into prime or if those should go into studies - I put them in prime just because.  Anyway, I think you can understand what I was trying to achieve in my 0_Edit and 1_Alpha work I did manually.

I was mentioning 1_Alpha as something you can look at while doing 0_Edit to see how that would change existing 1_Alpha setup.  That way we're exploring all the aspects while working through the details of what you can and can't bring back or how we adjust the wording of what is there to make it more acceptable to the final outcome for the workflow.

What other questions do you have or can you now ensure that the plan is updated with details so enough and that we can review what you are going to do, what you can re-use already what needs to change and how it'll all work.  We want to apply the learnings of what you see in those hand-curated examples to bring back into the existing 0_Edit and 1_Alpha workflows.  I actually think we can add the 1_Prime outfits back under 1_Prime as it's a way to ensure we can adapt the image early on and see how that person looks in a few different outfits based on their existing outfit.   Where you have things that you need to "leave behind" either entire workflows or adapt explicit content to something acceptable for the same purpose, I just need to know so that I can pay attention to those things.  Given what we're doing - we might also want to bring the Bench up into 1_Prime.  Ultimately I think what is in the Bench should also move into 2_Studies.  So we can work on a few things in 1_Prime and 2_Studies to ensure that as we get into the workflows that apply more complicated changes that we first verify that we like various poses, clothing, etc... That make sense?  Incorporate that all into a single body of work for updating the templates, sets and art files so that we can re-generate everything and re-publish Drakness or Angel Primes?

I should also add - do not remove any existing pieces from the generation, we will clean-up some experiments later on - for now, it's about adding, updating and addressing sequence of items in prompts, etc... just not removing stuff.  That'll come next round.

Use the slight change specified in the workflows, but as a .json file to provide that - in case we want other versions to either preserve or make more significant changes.  A slight improvement the way defined was ensuring proper tone which reduced tan lines and other aspects of certain image.

I want to leverage the ones that are in the ComfyUI directory as the "go to" version.  The existing workflows need to be either replaced or adapted to align to what I have now.  Existing ones were pulled before I had a chance to fine tune them, so they were not working properly.

You're planning to work on all the templates, not just clean-up true?  But we can start with clean-up if that's easier and then move onto all the others.  If so, I approve to get started.

Some of those policies aren't explicit to edit and could be used more generally in art - like camera, lighting, and such - so the location of the data/art should be in a more general place and not specific to edit.  That's ultimately the goal of how we define all the re-usable art .json files.  I might only be using them in edit now - but maybe they make sense to pull into other workflows as well.  So, look more broadly at all the data/art to figure out where to put them.

I also want to avoid creating a new set of tags if there are existing ones already handled in other stages of the workflow process - just also making that more clear in how it should be a single and fully integrated workflow pipeline and how all templates use same or similar tags - it's just a matter of what .json data is provided for the purpose.  I believe there is a master scheme for them all - so we can ensure that we address duplication as we do this.  When you find those, we should discuss how to move forward as well.  It can be a Q&A as needed to we can even address any existing duplication.  Don't forget what you're doing, but keep this in mind as you revise the work and plans.  Ultimately, I also want the 0_Edit available in every workspace, not just the Angel Primes and not just under the female - it's the entire suite of workspaces that I'd want to edit and that way the filenames will include the character if assigned.  The general female one is actually going to end up in Sovereign Females workspace instead of Angel Primes.  Just more clean-up and work we need to do - by adding that new Sovereign Females to the mix.  That ComfyUI workspaces exists, but I don't think it's part of our repo and workspaces.json file yet.  That way we can clean-up the Angel Primes general purpose female workflows - which was where many of these experiemnts started at.  Hope that all makes sense in the end goal of all this work as well.  When we're done - I'd like to re-publish all the workspaces that would be impacted by these new 0_Edit and 1_Alpha changes.  If you have to do a deeper inspection on how that all works, we can also go through that and any Q&A that results.  Incrementally we're getting there, one step at a time and I'll continue to provide feedback as we go.

Use WEARING for all stages - not just cleanup but consistently across them all.  Preserve any specific .json files in the right place in the data/art so things are re-usable.  Might mean more variations on existing wardrobe items or a new adaptation - like the cropping of existing and such - all could apply.

One clarification on the deluxe, we should be explicitly applying clothing or saying anything, that's should really be taking any incoming image and just applying the scenery, pose, etc... whatever outfit is wearing, I don't think I was specifying a fully clothed person.  It was adding shoes for sure, but if I take an original in a bikini I don't want additional clothing added.  It's whatever is in the original - basically by not expliciting saying anything, we let the model just take the incoming image.  I want to avoid saying things like "fully clothed" if that's  not what the original is.  Make sense?  So let's scale that back so we don't actually trigger additional clothing being added in any edits where we're not being explicit about the WEARING ... sometimes we don't even want that included.  If that makes sense.

I'd even remove the reference to "clothed" from the .json files so it's clear we're not driving the models to invent additional clothing.  It's only when we're explicitly trying to adapt or change clothing we need to include the WEARING statement.  It can be in the template as the optional field - which we support that as well.  Things can be optional and if not present in the .json art file then we don't force something into the final workflow.

We can even adjust the names of the .json files so it doesn't include -clothed in the names when we're not explicitly driving at that as well.  Just so it's clear to what the purpose is of the workflow.  That way I don't get confused when the name of the .json doesn't align with the purpose of the workflow. Don't lost track of wha tyou're doing, so keep on rolling with this series of updates.  We're making solid progress on getting our system unified.

I think we're good to continue and get through the full and complete process - which should include moving the female set form Angel Primes to Sovereign Females and publishing it there.  Maybe that's the first place to publish is for both Angel Primes and Sovereign Females.  Both of which exist and might already have some existing edit files - so we'll need to understand what happens during that publish.

Move it from Angel Primes and into Sovereign Females.  We'll get Angel Primes cleaned up and won't use that for general image processing for Prospects and Potentials - which is what Sovereign Females is designed to be used for.

the Sovereign Females already has a copy of the alpha female directory when I cloned that workspace - so that's where it replace those and then what is in angel primes would get cleaned up.  Probably want to exclude the male from the Sovereign Females - we need another workspace for Sovereign Males in the future - but that's not important now.  Just the Angel Primes and Sovereign Females.
````
<!-- markdownlint-enable MD013 -->

## Nov 25 motion studies direction - verbatim chat

Coverage: spine WFM1 owns the selected layout, cross-set source and generated
workflow migration, workspace assessment, verification and cleanup guidance.

<!-- markdownlint-disable MD013 -->
````text
Hey - since we're moving things around and creating such a big change already - can we jump ahead and move the Bench/motions into 2_Studies/motions and ensure all the paths and scaffolding and just the setup overall is done properly?  It seems like that would be most appropriate phase where to test out the motions across ALL the sets and how everything is handled.  That also would involve cleaning up generated prompts, workflows and any deployments as well.  If the deployments are self-healing, that's great.  If not, I just need to know what I need to do manually to cleanup any existing workspaces.
````
<!-- markdownlint-enable MD013 -->

## Nov 25 workspace rollout approval - verbatim chat

Coverage: WFM1 owns installed rollout, the unavailable Male home exception and
the remaining human acceptance gate. Manual and other protected folders stay
untouched.

<!-- markdownlint-disable MD013 -->
````text
You can do the manual clean-up in the workspaces for me - I approve that.  And we can deploy them all so that any older alpha and bench directories are actually cleaned up in any workspace.  Anything in zz_shots or other folders you can leave alone.  I'd like to see it all happen and get the workspaces ready for me to test where we are at now.  Then I can get feedback and we can discuss a few other things.
````
<!-- markdownlint-enable MD013 -->

## Nov 25 full phase organization request - verbatim chat

Coverage: WFO1 owns Male retirement; WFO2 owns first-shot relocation and
input semantics; WFO3 owns celestial and outfit organization/coverage;
WFO4 owns Layers naming and the broader phase audit. Each includes its
source, scaffolding, generation, installation and verification dependencies.

<!-- markdownlint-disable MD013 -->
````text
1) We can remove and cleanup the Males and get things setup properly for when we do the actual deploy, so don't leave things hanging around in the existing workspaces for Males and we forget to clean them up.  I am ok with that.  2) I want to also move the 1b_Experiments into the 2_Bare folder since that's what they were about anyway and we'll work on those to see if we can't achieve the proper results for a bare-like image that doesn't have the stings of a bikini bleeding into an celestial outfit.  They can be in sub-folders as they are in the 1b_Experiments ... that's also an across the board clean-up.  3)  I want to ensure the C:\Soverign-Territories\soverign-territories\data\art\_sets\angel-primes\female\angelica\1_Alpha\2b_Experiments\celestial are incorporated into our normal 4_Outfits that we've setup and I also want the 4_Outfits to have some files directly in that directory and then have the other organized like a normal wardrobe is organized - so celestial is a subdirectory, other types of outfits align to our standard wardrobe definitions as well.  Basically, I want to get 1_Prime re-aligned and setup properly in ALL git, generations, scaffolding, manually updated in the ComfyUI so that this results in a fully clean and optimized series of MAJOR updates to the workflows, prompts and templates.  I have a lot of work to validate and I don't want to keep coming back and re-organizing things over and over again.  Also - in the outfits, if we need more variations for validation of other existing outfits - that's also fine to include for ALL the different characters and generic female and males.  Does this all make sense?  4)  I also noticed we use X Pose and X Head type references in some of the 3_Layers setup and we probably should fix up those names and remove the X type references and follow the standard naming convention we're following across the board.  At some point it seems to have mis-aligned on that in 3_Layers.  Basically, we're doing a wholesale pass at the organization of the structure of all the phases in the _sets and ensuring we're getting proper alignment.  It may not be documented anywhere and it's just inferred from how many things are organized, but seems like over time we've drifted in how some phases were defined and working.  Sorry for all the points - but do some quick analysis, confirm my assertions and we'll need to update the plans and get to work on this before I start any validations in ComfyUI
````
<!-- markdownlint-enable MD013 -->

## Nov 25 filename audit follow-up - verbatim chat

Coverage: WFO4 owns the full-phase filename audit, the first-shot `1b`
names and the Female Prime-input footwear naming corrections.

<!-- markdownlint-disable MD013 -->
```text
While your're doing all this - we'll need to fix up the filenames of things as I see 1b references in the things we move to 2_Bare and I see female-prime as references in the 3_Footwear.  Basically we need an audit on the naming of all the .json files in all phases to look for anomolies in the naming.
```
<!-- markdownlint-enable MD013 -->

## Nov 25 head naming follow-up - verbatim chat

Coverage: WFO4 includes current `X_Head` naming across applicable phases,
while preserving historical image and finals references.

```text
Let's also make sure x-head is covered as well - across the board.  Include this in all the other work as well.
```

## Nov 25 custom policy direction - verbatim chat

Coverage: WF1 owns this review proposal; WFC2 owns the selected pilot;
P15/P21 own broader slot and order mapping, P16 later implementation,
P19/P20 workspace and manual integration,
and P11/P12 plus R16/R44 the input and lineage boundaries.

<!-- markdownlint-disable MD013 -->
````text
Great - I think the framework is there to get the things I want - I may need to ask for placeholders for additional workflows and align them to existing approaches - and we can stay away from terms in the names of workflow that make sense to me, but cause issues with your ability to help.  Like if I did want to expand on the various having another more detailed 0_edit/0b_background workflow to have a result-clear-expanded that I could provide more things to clear, whether it's food items, hats, etc... we could sketch one of those out and I could update that one to be more detailed on what other things to clear in my own language?  Maybe it's more of a _Custom version result-clear-custom.json and what we could do with that thought is layer in various "custom" workflows and custom art files in various areas that I can provide my own custom hints for various tags that just refine all areas.  Including other custom policies for different tags?  I guess that's probably the way to handle the borderline is to figure out how we put together a framework to allow custom art files, get them wired up and you just put placeholder text for me to write directly?  Is that a solid concept on how to draw the right separation?  Especially in 0_Edit where I am learning how to get results - which may carry forward to having custom in other stages as well.  OR figure out how to write in an optional custom type tag that I can provide in different areas across the board?  Something that doesn't force so many additional workflows, but I could take any given workflow there's be a place for different custom tags - whether it be lighting, camera position, results, body, eyes, etc... and I could still re-use existing tasteful things by default, but have options in certain sets for specific characters to provide additional information that fits into the right spot in the generated prompt?  That's an idea to think about how within our current model we can do that.  Then I have some freedom doesn't force me to change a global art, but in a set I can add in some?

Why don't you analyze the entire suite of files and figure out where we could have custom policies that in any given set I could provide that support primary tags as it doesn't have to be every single one and we can have a docs/plan I can review on how to support custom art policies that attach to the right places in the generated prompts and ultimately the workflow.  Which tags do they tie to, where to store them - maybe general ones for me and also specifiic ones that might for a specific workflow in a specific set for a specific character.

I like the proposal in general, but let's create a new 0_Edit/0b_Background/ xxxx_Custom workflow and wire up a few policies around lighting, body, result, wearing and a few others ... create the custom policies and let's see how it works in practice.

Can you help me construct some of the custom policies in a way that adapt the workflow in the sense of how we normally are doing things for the background, like changing camera angle, lighting, body, etc.... filling in each custom policy so I can see how it chanes from the original background.  Maybe hair color, body shape, skin tone.   So it's not just a blank slate for me.  Basically transforming things from the normal workflow to something we want to adjust, what she's holding, maybe applying new attributes.  Basically, how the custom policies can transform the image.  Take each one and put in some example that helps me figure it out.  Then, I'd also like to figure out how that applies to 1_Prime and future phases.   I just need to see how each custom tag can be applied in all stages.  Not just a policy for edit, but overall.  I know we focused on edit, but my mind wants to see the lager implication of how it all fits together and so if I want a standard policy to apply beyond edit, how does that work.  Say, I want the standard body details, skin tone or additional eye liner to be applied across multiple characters and not have to repeat it.  How do I do that?  For now, the policies seems to be in edits, but I also want to see the larger set.  While I appreciate we focus on edits as that's where I likely enforce most of them.  How does the framework look when I want to force or drive things in all the later phase?  Please implement that full stack on all phase and then I can review tomorrow.  I just want to see how it applies beyond edit and to any tag or attribute in the schema.
````
<!-- markdownlint-enable MD013 -->

## Nov 30 Alpha audit and plan direction - verbatim chat

Coverage: the [Alpha structure and pose audit and plan](#nov-30-alpha-structure-and-pose-audit-and-plan)
maps this request to WFA1, P11, P14-P16, P6 and P8. Repository variants are
implemented; visual acceptance and deployment remain separate.

<!-- markdownlint-disable MD013 -->
```text
We don't need to use the word audition in the actual filenames, but I like the idea of keeping the ones that exist, but wanting to make sure that in 1_Alpha we are allowing for hairstyle to indicate pulled forward over the shoulders instead of it falling behind - I think it might happen in some in 1_Alpha, but not all.  Ideally each of the ones that are doing a full body shot would provide the standard (which is the a-pose) as well as a three-quarter.txt version of the same.  I do think that we might want to adjust components instead of having the camera, background, etc.. buried in the templates - since we not have those components that we did not have in the past.  So there is some work to do so that if I adjust the re-usable camera, color of the studio background, etc... it's not hidden away in the templates.  The templates have a few things in them as drivers - but many things should come from components.  Does that make sense in trying to adapt and move things ahead.  So - if you sould do the work on 1_Alpha to add in both 3/4 versions and any other standard studio pose in all the sub-phases where it makes sense, then I can get proper version - basically that allows for those key generated images to be correct.  One main thing is to ensure we express the key things around keeping likeness for face, and getting the proper studio shot.  Yes, some of the 1_Alpha are applying the characteristics of the character to adapt some things, but not all of them drive at things like hairstyle or maybe I missed where that happens.  What I am noticing is that the 0_Edit versions are doing a better job at keeping the likeness and generating images in poses that look more like the original.  I understand when we change hair color, body shape, etc... that things won't be exact - but I feel like we need to take what we learned in 0_Edit and added new components and apply those forward, but keep with the focus that in 1_Alpha it's all about trying to generate the key images we'll use for all future stages.  So getting it right is important.  Can you do a deep audit, come up with a plan for what we need to do and write that up in docs/plans for improving the 1_Alpha series and we'll then figure out if we need to do the same for any other future phases as well.  Also, if there are fragments of older .json files or templates no longer used - add a section in the audit about those as we might clean-up things that aren't actually used any more.  I'm heading to bed - I'll see you later.  The focus here is on the templates and the main .json data that go along with them - not updating instructions in existing .json data files or even worrying about the contents.  It's more about getting the structure of the 1_Alpha and the templates updated so we can support this ability to have more poses.

Comparing things to 0_Edit is the best way to understand what all the new components are that were built for the studio pieces and poses.  That's where we refined out approach on components and templates.  There's still work to do there - but we can take what we learned and push that into 1_Alpha and still stick with the purpose and intent of each of the sub-phases in 1_Alpha

I am fine with you moving ahead with additions and changes as long as for each of the sub-phases the goals are clear.  In 1_Alpha we do want to keep the face - which I guess is why the firered had a lock, but ideally in all the 1_Alpha there is an emphasis on keeping the face likeness and if we aren't forcing hairstyle, we express to keep existing as well.  It all depends on whether the hair coloring we provide also includes a hairstyle or not.  I think the intention was that we would be specifying a unique hairstyle from the main character art - but maybe I just didn't see that coming through or we missed that.  We just need to ensure that in 1_Alpha we have enough tags in the templates to get all the things we want from the character as well as re-usable poses, camera, background and etc all pushed forward and we take things out of the template .txt files that can be re-usable across all phases.  So you can adjust the template .txt files instead of creating new so we can also focus the templates on being specific to each purpose and unique where truly needed or re-used and leverage components.  You have my full permission to go ahead with the changes since our previous work is committed and pushed and we can track what these changes will be prior to accepting them all.

I like the updates, just wondering if we can simplify and shorten some of the names as it has a side-effect of making file names much longer.  So having some of the files more concise names is something I wanted to do and we can explain in the top of the .json files what they are for.  That could apply even to other existing .json files where the names are quite long.  But there is a naming convention for how the first portions of the names align with placement in the directories and the trailing portion is what extends the filenames.  Does that make since in helping me simplify this as well - and if you see other ones in the same phases with long names we can adjust those and maybe we define a new standard for shorter convention that still makes sense?  I'm also wondering about the face-lock and whether it should only be fire-red or if that's more a universal thing for the phase and the photo shots we're generating?  Basically, taking learnings from other things we're doing and making sure they are re-usable and not specific to a phase, ai model or template is important.  While there may be select cases for that - our standards are re-use and consistency and reducing unnecessary duplication or splitting.

I'm also thinking the legacy A-Pose could have one foot slightly forward?  one knee bent or maybe just a shifted weight?  Giving the AI model just a bit more flexibility in how it chooses to render things?  While that might make a good straight shot, I feel like we lose some aspects even with that pose.  Just more things to think about - but I like how we're expanding on the universe.  I'd also like one last pass to look for workflows or templates that are essentially duplicates of each other as well.  Just more things to keep adding to your list, I'll review the final decisions you make and if you have more recommendations that align with this train of thought, feel free to expand on the universe of workflows and/or remember to call out things we can look to sunset and remove.  Simplification, re-use, concise filenames where possible.  All key themes you can see emerging as the maintenance of things long term is important and ensuring that when we want to introduce a new "crouch" to things like 1_Alpha that it's a simple approach of re-using existing crouch pose and adding the respective .json data files with proper inputs to make it easy.  Ultimately, I feel like I need to build a better system just to manage it all - but for now we do it the way we're doing it.  So keep up the good work and provide me the final recap of what you have accomplished.  Ensure all docs/plans are updated and let me know any other remaininig items we still need to work on.  I can do validation and verification of the workflows when we re-generate and publish them to the workspaces.

I did want to see both 3q variations of poses the 3qr(relaxed) and 3qg(grounded) and now a crouch and we don't need -pose in there, coming up with a convention where we just state the pose abbreviation or word at the end and don't need to use the word -pose will help as well.  Basically anything named the same and has the suffix that becomes standard will be well-known.  One last thing, now I'm leaving so get it all done and I'll see you tomorrow.

There's also a place where -audition was put into the names and that's probably overkill as well.  Basically that's the look across the names where we can simplify as a whole.  Now that's my last and I really am leaving.  See you tomorrow.  Don't forget the entire scope of our work.

What does "Select an incoming full-body grounded three-quarter reference; preserve its pose." in the files - some have a view compontent and I guess I am confused when I see this as the source posse instead of picking a .json file that explains the pose.

Well, what we want if we're enforcing a pose is to drive that pose - so the previous template may have been a mistake or not what we were thinking about accomplishing.  I would want anything where we are driving a pose to have the right tags and re-usable .json files in place.  At one point, I thought those templates did specify a standard A-pose, but maybe that's where some templates fell behind and we're now catching up to make them all better in 1_Alpha.  I hope that makes sense in how 1_Alpha can take raw images and/or images from a previous step - so we can't always assume a pose it kept - unless we want a variation that just keeps the pose and we then support apose, 3qr, 3qg and crouch.

Is the prime outfit template suitable and aligned with how all the other templates are aligned and proper order of items?  It likely could be - just one more thing to audit in all templates for 1_Alpha.  I know sometimes we have the keywords ahead of the tags and other times w we don't.  When it's required, normally the keywords were in the template.  So that's just a few final pieces to audit for quality and consistency in our work.  Ordering of items matters a lot and that's one key thing I have learned and sometimes why things are duplicated slightly to re-enforce specific aspects in a final prompt when there are a lot of words/tokens in the prompt.

Our tests of the prompts has too many assumptions about the exact statements in the prompts and should be more generalized - that's something that I stumbled on earlier in terms of it looking for too much specific wording in cases and then failing when we make updates.  So - if you see obvious places where we need to relax on specific phrases and allow for things to be added more dynamically that'll be important in the long run.  Does that also make sense in the prompt gen tests?  That's a touch of clean-up you can do as well.

They should be focused on testing the features and not as much specific content that's included in .json files directly.  Because the .json files are data and not "code" and will be edited by hand over time.  this applies to more than 1_Alpha - it's really all the prompt gen tests.  Otherwise, the tests are "fixed" to current .json data set.
```
<!-- markdownlint-enable MD013 -->

## Alpha folder organization request - verbatim chat

Coverage: [Alpha folder organization follow-up](#alpha-folder-organization-follow-up)
maps the moves, outfit examples, scaffolding and remaining workspace gates.

<!-- markdownlint-disable MD013 -->
```text
I have a few things I would like moved before we proceed - I would like the 1_Prime prime-ordered variations moved into 1_Prime/ordered directory since.  I would also like the 2_Bare preserve-prime moved into 2_Bare/preserve and remove the -prime from the filename -preserve is enough.  I would like the 3_Footwear to have a barefoot and heels subdirectories and move the files into respective location.  I would like 4_Outfits/celestial to be organized with subdirectories as well.  Could we also add a few other types of outfits and get them organized as well?  That will help reduce the clutter in viewing the workflows in ComfyUI.  I may have further organizational things to do later on, but this is first pass we can do quickly and ensure any scaffolding and all the links for any processing the files is corrected.
```
<!-- markdownlint-enable MD013 -->

## Dec 1 Edit series consistency - verbatim feedback

The [review and proposed sequence](#dec-1-edit-series-consistency-review)
maps this source to existing owners. Trailing whitespace is normalized here;
the original remains review-pending and unchanged.

<!-- markdownlint-disable MD013 -->
````text
# Edit Series Consistency

I want to circle back on the workflows for the 0_Edit phase and ensure we have consistency in how those are organized and what the purpose of each -xxxx workflow is supposed to be doing in each series.

## 0_Edit/background

The purpose of this series is to remove the background, logos, accessories and such from the images.

- edit-background: is supposed to remove the background, logos, accessories, and any other unwanted elements from the images.  Not apply any characteristics
- edit-background-bust: applies just the bust enhancment on top of the background
- edit-background-basic: applies some basic character attributes on top of the standard background (this should also include bust)
- edit-background-enhance: should apply the full set of character enhancements on top of the background
- edit-background-plus: adapts the outfit on top of all the other enhancements
- edit-background-custom: this one should be there for me to have custom control over the background, edit_task, result and wearing items.

## 0_Edit/cleanup

This should have the same sort of series as the background, but extends the background to the full image and focus just on removing unwanted elements from the images without adding any new characteristics or enhancements.

- edit-cleanup: removes unwanted elements from the images without adding any new characteristics
- edit-cleanup-bust: removes unwanted elements while applying just the bust enhancement
- edit-cleanup-basic: removes unwanted elements while applying some basic character attributes
- edit-cleanup-enhance: removes unwanted elements while applying the full set of character enhancements
- edit-cleanup-plus: removes unwanted elements while adapting the outfit on top of all the other enhancements
- edit-cleanup-custom: this one should be there for me to have custom control over the background, edit_task, result and wearing items.

## 0_Edit/enhance

This series should also extend the background and should focus on enhancing the images with various character attributes and improvements, without necessarily removing unwanted elements.  This one also focuses on enhancing and adapting the outfit on top of the existing image.

- edit-enhance: applies the full set of character enhancements to the images
- edit-enhance-bust: applies just the bust enhancement on top of the base image
- edit-enhance-basic: applies some basic character attributes on top of the base image
- edit-enhance-plus: adapts the outfit on top of all the other enhancements
- edit-enhance-custom: this one should be there for me to have custom control over the background, edit_task, result and wearing items.

## 0_Edit/full

This is one that provides a full head-to-toe version of the character and should also have the same sub-series as the others in terms of what enhancements, body and other attributes are applied.

- edit-full: applies the full set of character enhancements to the full image
- edit-full-bust: applies just the bust enhancement on top of the full image
- edit-full-basic: applies some basic character attributes on top of the full image
- edit-full-plus: adapts the outfit on top of all the other enhancements
- edit-full-custom: this one should be there for me to have custom control over the background, edit_task, result and wearing items.
- edit-full-enhance: applies the full set of character enhancements on top of the full image

## 0_Edit/deluxe

This series is intended to take the character into a series of real-world poses in a bedroom setting, so I think what needs to happen here is not to use the same outfit, like we're doing - but to have an adaptation for wearing a modified version of the outfit in some sort of various set of changes in each of the deluxe workflows.  It should also be applying the full set of enhancements to each of the images in the series.  It doesn't need all the variations.

Each should have their own edit_task, result and wearing that adapts the existing outfit and uses the same fabric to construct a new an appropriate outfit for the setting.  Some can be a bra and panties set, others can be nightwear or casual indoor clothing, depending on the specific deluxe workflow.  Maybe some have a bikini if we're going for a more playful or summer-themed setting.  Others can be more intimate and romantic and others can be different times of year or day.  Morning robe or evening gown can also be considered depending on the context.  There are quite a few flows and being able to see just how the images can be modified will be useful in helping overall.

We should also ensure that the background also leverages the existing background to help construct the theme for the setting as well.  That includes whether it's night or day or the window has a view of the existing background or other things we can do to make it so it's not just a basic and bland setting.

This one will need more discussion potentially or a more of a proposal.

## 0_Edit/pose

This one just has a few simple poses and we probably need to think more about how this series is rendered and aligns to the previous items.  It's intended to show more of a few basic poses during edit and it should be leveraging the existing background and also applying the full set of enhancements to the character in all poses.  It's similar to deluxe, but focuses more on the variety of poses rather than the setting and pose adaptations.

## Additionally

Given these focal areas, I think each of the series should have their own set of edit_task, result and wearing items and for now can simply extend some shared ones, but that gives me the opportunity to later on replace them with appropriate wording.

Basically each one should be setup to allow me to have full control over the background, edit_task, result and wearing items, so that I can adapt the character and setting appropriately for each series.

Does this all make sense?   Consistency and flexibility in each of those areas will help me figure out how to get the images into the pipeline that might not be quite ready to go there directly.  Sometimes removing the background helps, sometimes just cleaning things up helps and other times I need to render a full version if it's just a head-shot and then get it ready.

## Final

In all of these 0_Edit we need to ensure that we force and maintain the likeness so that we don't accidentally alter the face while doing the other items.  So we need to confirm that is in place as well because even changing the hair and other aspects could alter the face and we don't want to do that.
````

### Related chat

```text
Please review the feedback on the edit_series_consistency.md and once we're done with all that work and any q&a we can generate and re-publish and audit the workspaces looking for orphaned workflows that were pre-existing or manually created.

What is in background is close - but not exactly perfect.  If you have questions - stop and ask and let me know what the docs/plans are for this work ahead of starting it.

Basic should focus on the basic attributes of the character, hair color, eyes, skin, bust.  But not all other body/figure aspects that are eventually provided in the 1_Prime.  The focus of edit is to try and edit things without totally transforming the person in the image.  I think that in the background we do have that -basic close, but it's not applying bust.

Enhance was intended to include more of the figure that would come in 1_Alpha, but was focused on the existing pose, scene, etc... so, in background, cleanup and enhance it should be trying to force/keep the existing pose.  Sometimes it might expand the framing of the person - but it need to ensure it expands it in the same pose, not a new or generic pose.  So, an enhance is trying add more of the figure and characteristics of the person.  A generic female is appropriate for the basic female set, but for all real characters it should use their body art files.

Yes, the standard edit-full shouldn't apply the characteristics and is just taking the incoming image and making it a full view and expanding the pose for head-to-toe view, so even a headshot in this case should expand to full.  So in those cases referencing the full head to to view of a person is fine, but also trying to get the model to expand the background and appropraite pose to align is important.  It's not doing that in current state.

Ideally it each of the -xxxxx variations should be applying the characteristics from the character and not preseerving the images.  The standard (non -xxxx) variants should be trying to keep the existing characteristics.  That's the same for each and  should be the same with standard background and cleanup (without the -xxxxx).  It's the -xxxx versions that apply the characteristics in small and incremental chunks - if that makes sense.  Even standard enhance should do that, but also apply the outfit enhancements (that we need to work on) - making the outfit contoured and changing or removing outer jackets and such.  Basically enhance is trying to get to a point where we're seeing more of the figure and not having outerwear.  So in this phase we're trying to see more about what that image will render to as we adapt the clothing.

preserve

We can make that outfit treatment more refine and align to how all others work - maybe it's a more standard two-piece string bikini outfit that shows off the person for all -plus variations.  Where the other enhancements are focused on contour, jackets, etc... but in all -plus we're trying to get a better visual of the character in the context of their existing background, backdrop, pose, etc... and each one is focused on how it manages that background and environment.

gender_appropriate

Oh - and plus should retain existing fabric not invent something new

I guess in that case - we can let the model choose what it does rather trying to force something.  In most cases there is a shoulder that shows some fabric - so it can then choose that color to use.  I normally don't have pure head-shots that are face only without any fabric.

Maybe the statements in Azaline need to be adapted so it's not relying on the incoming photo, but does define colors -that's a gap in how Azaline is constructed if it's not specific enough to apply colors.  Not sure why I put it that way - maybe it's because I like the person and didn't know how to describe the colors and highlights - so we should just pick something that alignes with Azaline as the character and color scheme.

use_listed

same_rule

approve

chest_only

Same level as we're doing for females in terms of the figure and such.  Parallel

full_figure

adapt

replace

Yes, 0_Edit/xxxx should have a pre-defined -custom and setup with the proper placeholder .json files.  I believe in the custom approach the .json can either extend and append or override - we just need to make sure it's clear in any custom what we're doing.  So we can put in something that's interesting - like making someone hold a coffee cup, wine glass or whatever I want to see them doing in the -custom variant.

You can start and we can go through more Q&A if you run into issues or questions while we go.  This is a bit of an overhaul on the 0_Edit (I understand it's a big update) so feel free to pause and ask questions if necessary to continue.  Otherwise, let's get going.

Give me a specific example of the conflict so I'm more clear.  The goal is that in 0_Edit should be more focused on existing real-person and adapting their existing outfit and not totally transforming it with the character attributes.  But I need a concrete example.

Well - in plus where I said it should be a bikini in the same fabric that is an adaptation of the existing.  So it's fine to adapt the outfit, remove the jacket, make it contoured and other effects in those items.  So we don't take it directly from the image as we progress through the variations.

What do you mean about revealing?

update_nonexplicit

It's more about ensuring you describe the adaptation in a way that the model knows how to get to the final outfit based on the original.  If I just stay a bikini - it picks a color randomly - but if it's a two-piece string bikini or bralet and panties or whatver, but indicate to use the existing fabric then it will automatically get to that outfit without having to be explicit about "removal" of items.  It's about the positive statements about what we want to do.

As you can see - we're already doing that ... but it wasn't a string bikini, but that's where we can define more clothing options that preserve the fabric.

Character data is maintained by hand and shouldn't be added into new .json files, so I'm unclear what the issue is within the framework of how it all works together.  All the new .json files shouldn't include explicit details or be copying what is in a character already defined.

That's the way the process is supposed to work in terms of creating the framework for how the assembly is done and managed separately.  We took time to draft those boundaries up in how the separation of responsibilities was working and this awas part of our working agreement in terms of how you create the structures and any pre-defined and hand curated .json files aren't something you touch or edit but flow throught the system.

I expect all the templates and files to use existing character fields because even if you split them up, eventually they'd be referenced in a flow so the outcome is always the same.  The dividing line was that you can build the framework and setup all the pieces and it was up to me to deal with hand-curating the character fields.  If you setup a new character you'd not include those details and I'd have to hand-edit it later.  Which is what I did do as we agreed in previous chat and not those fields are part of the art system.  Either way, the system was designed to keep the separation of this specific issue in mind when generating new _sets and workflows as you as the AI are never writing those details specifically.

Ok so where are we at now?

Does the scaffolding create all the items in the _sets or how are all those created and pulled together?  That was also something that I was always unclear on.  I see the sovereign-females _set is updated, but how does that expand to all sets - yet still allowing me to manage the hand curated character definitions.

I think that's the right next step and then we can generate and publish and I'll pull up the workspaces and verify.

Is there a consistency issue in the generic female character definition from the assigned characters that needs to be re-aligned during this process to ensure the templates and how the images work are consistent across sets?

Let's expand the pattern of the 0_Edit to all the defined characters, I still don't see the complete set in angel-primes and other sets.

If you have to replace existing to get them to align to the new approach that's fine.  We need consistency in all the sets

as long as it relies on the character definitions for their specific details

It's likely our testing is too tightly coupled to specific text in .json data files and that's an issue we found in the past that we need to adjust the tests to not focus on the .json data contents as much as the structure of the output.

There is a lot of fixed prose that was buried into the tests - which at the time was fine, but for long term it's too fragile.

The only way that prose would be right for tests is if we have test or mock data that we're using and not live data files that can change as we review prompts.  So maybe it's the way we are "testing" that eventually needs more work - but that can be another day.  For now, we just adjust how we're doing the tests and prose it's looking for to focus on structure and such.

From a deployment perspective, you can override anything I was working on locally in the workspaces - as long as there is a tmp backup to recover from.
```
<!-- markdownlint-enable MD013 -->

## Dec 2 deployed workflow structure - verbatim feedback and chat

Coverage: WFP0-WFP7 in the supporting plan; P9 retains related runbook updates, P19 retains
workspace inventory and manual-source reconciliation. The original feedback
remains in place pending review; this copy is not a filing or apply receipt.
Its original trailing spaces are intentionally preserved in the quoted block.

### Source: `feedback/deployed_workflow_structure.md`

```text
# Deployed Workflow Structure

We need to audit the deployed workflow structure to ensure it aligns with our intended design and operational requirements.  We spent time to fix up the location of the .json files in the data/art for the sets, but the mapping for a few things being deployed aren't in alignment with the work we did to deploy and some older/residual files are in place. This audit will help us identify discrepancies, remove outdated files, and ensure that the deployed structure accurately reflects our intended organization and workflow.

## Audit Steps

1. **Review Deployed Files**: Examine the current deployed files and their locations to identify any discrepancies with the intended structure.
2. **Compare with Intended Structure**: Cross-check the deployed structure against the intended organization and workflow to spot misalignments.
3. **Identify Outdated Files**: Look for older or residual files that are no longer relevant and should be removed.
4. **Update Mappings**: Correct any mappings that are not in alignment with the deployed structure.
5. **Document Changes**: Keep a record of the changes made during the audit for future reference and accountability.
6. **Verify Deployment**: After making adjustments, verify that the deployed structure now accurately reflects the intended organization and workflow.

## Specific Issues

- 2_Bare/base is still deployed to 2_Bare/bare-base
- I manually deleted 2_Bare/neutral-base for Angelica - but it exists in Azaline and others alongside 2_Bare/neutral
- 2_Bare/neutral has some files for FireRed in 3G, 3R, and Crouch subdirectories
- 3_Footwear has some files directly there and other files in 3_Footwear/barefoot and 3_Footwear/heels and based on the .json files all should be in either barefoot or heels
- 4_Outfits has several issues that do not align to the data/art ... I'll let you sort them out.
- There could be more examples, but these are the ones I was checking in 1_Alpha and it's indicative of the types of discrepancies we might encounter in other phases as well.

## Notes

- You can start by auditing the Angel Primes workspace for where the workflow .json files are in contrast to the original intended structure and re-organization we did in the data/art for the angel primes set.  Pay close attention to any discrepancies and make note of any outdated or misaligned files that need to be addressed.

I understand that the data/art structure doesn't directly imply where the final generated workflow will land, but that's something we need to figure out if we can simplify and reduce mapping and ensure a more streamlined deployment process.  That would mean, that by default we align to the structure of a new .json file and it's intended directory structure and only have some sort of mapping as an exception.  It seems like it's more the rule to map things than an exception.

Basically the audit should review both the output that was delivered along with the actual code and how it determines the structure for where the workflow lands.

I want that audit, analysis done - no changes, just the audit and you can recommend simplifications or adaptations.  Just don't change anything.  Maybe we put more structure into where the generated workflow files land and reduce the need for extensive mapping.  Today they land in a flat directory structure during generation, but preserving the original structure of the data/art might reduce any mapping required and simplify the process.

- Focus on understanding the current mapping logic and how it affects the final deployment structure.
- Identify areas where the mapping can be simplified or eliminated by preserving the original directory structure.
- Pay attention to any inconsistencies between the intended structure and the deployed structure, and document them thoroughly.
- Consider the impact of any proposed changes on the overall workflow and deployment process, ensuring that simplifications do not introduce new issues.

Essentially, then if I drop in a new .json file into the data/art for any _set, it will automatically follow the intended directory structure and reduce the need for additional mapping, assuming the deployment process respects the original structure.  The names of the files can change during the process, but the structure would remain in tact and not require additional steps.

That's one approach - another is a more dynamic approach that would still support a flatter generated structure, but then rely on the data/art structure for the placement during deployment or a pre-generated manifest for the deployment from generation which indicates more dynamically where things should go.

Maybe there is a third that simpler and still is much more dynamic in terms of the structure.

## Orphans

Given we have also moved things around, sometimes there are orphans that are existing in the workspace and we also would need to start to clean-up those files as part of the process.  Sometimes, I might have one dropped there by hand, so we'd need to carefully distinguish between intentional and unintentional orphans and handle them accordingly.  

I don't have a specific approach in mind, but as part of the audit we'll need to address that and then think about orphan clean-up while not disrupting intentional files that might co-exist in the same workflow directory.  I don't know what this truly means at this point - but knowing just how many orphans there are will help me with an approach.  I don't want it to be overcomplicated process.
```

### Subsequent user clarifications

```text
The two angelica Alpha_2_Bare are fine - but the neutral base are true orphans for clean-up.  Also note - we're only looking at the Angel workspace - this problem exists in other workspaces.  ... now, in terms of the solution, do any of them offer an ability to simplify steps in the process and potentially eliminate translation or mappings and allow some code or steps to be removed?  Or do the all still require the same steps in the flow?  I want that included as a way to look at potential benefits of code maintenance based on the solution as well as consequence for long term adjustment or re-adjustment of the source .json files - but in my ideal world ... adding a new .json file into data/art (if valid) should produce a prompt, workflow and be able for automatic deployment and not require additional work or steps to run.  It seems like this is a complication in todays generation pipeline.

Could we use the source folder for the data/art as the authority, but still support a dynamic new file that automatcally flows all the way through without anything else done - ultimately, the simplicity of not keeping things flat for generated files is fine as long as it's all automatic and dynamically handled when new files are dopped into place and doesn't require an in-direction that isn't based on the source location.

What I was asking is if we can keep the flat structures for prompts and workflows. The reasion is that since they are stored in git and shfiting them around just because I am changing the source .json in a data/set to help the final destination would likely cause deletes and re-adds in git (which I think is why things ended up the way they are in the first place) and we'd lose history on generated files since we would add new and delete old instead of keeping them flat.  But the problem was the choice of what was used for the deployment location.  In the early, early days - those were aligned by hand, in terms of the logic - but with growth of the data/set, we need to evolve and adapt.

Please update the document and include that as my preference from the audit.  Then we need a docs/plan and potentially updating docs/design or any other documentation that aligns with how the internals of the generation process work.  The priority is on a) dynamic support for data/art for new files, moved files, renamed files and the placement in the workspace aligns to those principles.  b) maintaining the flattened generated files for simplicity of structural changes that might happen, although renames will be an issue - but I can deal with any loss of history if automatic detection is not possible.  c) simplifying anything in the process as we do the work, if we find steps to reduce or consolidate or obsolete.  Once you have the documentation ready, I can review and we can think about next steps to get this done so the workspaces can get organized properly for me to actually test things.

How confident are you in the plans and have you done enough discovery of the code to know what you need to do to stay aligned to the approach?  I would want some level of automatic replacement for files we know we're processing - but in the case of finding something like the 2 examples I do want to keep, we would report that.  I hope that makes sense in trying to handle when I do move or renamed files and not leaving behind so many orphans.  If that's complicated and I must refrain from saving or dropping files into the location where we deploy files - I could accept that and focus on using my zz_ locations - it's just much less convenient.  So I guess it depends on whether or not we are tracking what we are deploying each time in manifests to detect for those types of moves and even understanding when a new data/art .json file is added that didn't exist before.  A master mainfest of what is currently deployed vs. tracing historical could prove useful.

Please work on the next steps to flesh out the design to a point where we are very confident in starting the coding process.  I'll return tomorrow and we can then decide on any open questions or agree to move forward.

What I'd like to see is that with a workspace we just assign higher level sets of workflows to publish - like the one for Drakness should just worry about the higher level folder that is deployed and it takes all the workflows in that area of the _set instead of listing out all the workflows in that workspace.  Would that also be a simplification we could do as part of this work?  Basically it just allows me to have a unique workspace for a single character if I choose, but I don't need ability to specific different workflows for that character in that workspace.  That was an over-engieering body of work.

That's exactly what I want to get into the design - simplification of all the pieces that organically grew and make it difficult to just drop in a new .json files into a _set and have it automatically deploy to which ever workspaces that hero is tied to.

Yes, that's exactly what I want - whatever the structure of the source .json files is - that's how things are deployed and we never need this workspace and workflow specific logic and it can be removed entirely and clean-up the files that are storing it as part of the work.  I'm also thinking the plan and design need to break into phases for implementation and we'd also want to ensure that proper logging, console output and even some performance metrics and timings are in place around any key areas that may take time.

I see the data/animation needs the same approach and that means we need to re-organize the data/animation _sets appropriately as part of the work.  Don't make an exception to the rule - force me to organize the source animation .json files the same way we do with the data/art it should be 100% consistent in how they are processed and deployed.  Same with the saveimage prefix and everything - same rules for data/art and data/animation.  So we'll need a phase 0 to stop and organize the video's into the proper structure of the .json files in data/animation ... that's what I want 100% consistency between the two.
```
