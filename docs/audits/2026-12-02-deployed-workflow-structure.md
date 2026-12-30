# Deployed workflow structure audit: Angel Primes

**Date:** December 2, 2026

**Status:** Review only. No workflow placement, mapping, cleanup or deployment
change is authorized by this audit.

## Scope and expectation

The user asked for an audit of **workflow JSON files in the workspace**, not
the images produced by those workflows. Inspection was limited to the
`female` and `male` trees in the Angel Primes ComfyUI workspace. Top-level
files and `zz_` trees are outside the audit and are not problems merely because
they exist. The user reports that the problem also exists in other workspaces;
their locations and counts have not been independently audited here.

Workspace root at inspection:
`B:\Comfy-Desktop\ComfyUI-Installs\Angel Primes\ComfyUI\user\default\workflows`.

The user clarified that generated workflow files should generally follow the
`data/art/_sets` directory structure, with multiple workflow JSONs together
in the corresponding family folder. The additional `3G`, `3R`, `Crouch` and
other SaveImage subsections are for organizing generated image output; they
do not imply a matching subdirectory per workflow JSON. This is the intended
direction for review, not an implemented change or permission to move files.

### User preference after the audit

The user prefers **source-folder authority for workspace placement while
keeping generated repository files flat/stable**, not mirroring every source
family in generated storage. The purpose is to avoid moving tracked generated
files whenever the source folders are reorganized. Generated workflow graphs
are already flat per engine/group/hero; current prompts are nested, so a
flat-prompt target would need a separately reviewed migration. Git may infer a
rename, but that is not guaranteed; the user accepts possible history loss
when a rename cannot be detected automatically.

The desired normal flow handles new, moved and renamed valid assemblies
dynamically, without per-file mapping or extra steps, and simplifies or removes
obsolete parts of the process where safe. The
[internal design proposal](../design/art-workflow-generation.md) and
[source-driven art pipeline plan](../plans/_archive/completed/2026-12-03-source-driven-art-pipeline.md)
develop that preference for review; neither authorizes code or workspace
changes. The user's original wording is preserved in the owning plan.

The ignored source feedback remains at `feedback/deployed_workflow_structure.md`.
It has not been moved or filed.

## Method and limitations

- Read the generation, deployment, status and tidy code and the
  [workflow runbook](../../workflows/README.md).
- Compared indexed Angel Primes workspace files by filename with the current
  prompt index and its prompt-directory components. Qwen, FireRed and MiniMax
  were included. Flows and video workflows were compared to their indexed
  prompt locations; they do not necessarily have a one-to-one art-set card.
- Compared the folders of 8,916 art-set cards across all sets with their
  declared prompt folders. The compared folder components matched in this
  snapshot; this count is not limited to Angel Primes.
- Ran read-only `tidy` and `finals sort` previews. No preview was applied.
  Findings and counts are a snapshot, not an ongoing inventory or proof of
  human acceptance.

The 7,279 audited files comprise 7,197 matching a current prompt-derived
workflow name and 82 without one. A name match does not prove a graph is
unedited, and no prompt match does not prove a file is disposable. The
comparison did not perform a full history or content review of each file.
Earlier status reported the four homes as aligned; that was a graph-value
comparison, **not** a placement check.

## Findings

### Source folders and actual placement

| Prompt phase | In matching prompt folder | Of those, image prefix has a subsection | In prefix subsection | In another folder |
| --- | ---: | ---: | ---: | ---: |
| `0_Edit` | 913 | 803 | 0 | 0 |
| `1_Alpha` | 1,072 | 940 | 73 | 329 |
| `2_Studies` | 1,109 | 1,020 | 0 | 0 |
| `3_Layers` | 264 | 242 | 0 | 0 |
| `4_Wardrobe` | 1,299 | 1,255 | 0 | 0 |
| `5_Scenes` | 1,544 | 1,452 | 0 | 0 |
| `6_Finish` | 44 | 0 | 0 | 0 |
| `7_Video` | 550 | 528 | 0 | 0 |
| **Total** | **6,795** | **6,240** | **73** | **329** |

For example, `Angelica_Qwen_Edit_Background_Basic.json` is in the
`female/Angelica/0_Edit/background` workflow folder, although its image
prefix includes `Basic`. That workspace placement agrees with the user's
clarified expectation. The 73 subsection placements and 329 other placements
are candidates for correction after an approved plan and collision review.

### Specific discrepancies

Counts combine Qwen and FireRed unless noted. They compare deployed names to
current prompt locations, which matched the corresponding art-card folders
where applicable.

| Observed workspace location | Source/prompt family location | Files | Detail |
| --- | --- | ---: | --- |
| `female/<Hero>/1_Alpha/2_Bare/bare-base` | `2_Bare/base` | 88 | Four names per engine across 11 female heroes. |
| `female/<Hero>/1_Alpha/3_Footwear` | `3_Footwear/barefoot` or `heels` | 44 | The base barefoot and heels files are loose in the parent. |
| `female/<Hero>/1_Alpha/4_Outfits/celestial` | `celestial/core`, `plate`, `platefitted` or `suit` | 88 | Four base families per engine across 11 female heroes. |
| `female/<Hero>/1_Alpha/4_Outfits/celestial/plate` | `celestial/platefitted` | 88 | Four fitted variants per engine across 11 female heroes. |
| `<division>/<Hero>/1_Alpha/1_Prime` | `1_Prime/ordered` | 21 | Qwen `Ordered_Audition` files: ten female, 11 male. |
| `female/<Hero>/1_Alpha/2_Bare/neutral/3G`, `3R`, `Crouch` | `2_Bare/neutral` | 33 | FireRed variants in image-prefix subsections, across 11 female heroes. |
| `female/<Hero>/1_Alpha/2_Bare/preserve/3G`, `3R`, `A`, `Crouch` | `2_Bare/preserve` | 40 | FireRed variants in image-prefix subsections, across ten female heroes. |

For `0_Edit`, no matched workflow was found outside its prompt folder.
The discrepancy there is **the current rule for a future new deployment or
tidy**, not an observed misplacement of those existing files.

### Orphan review: user clarification

The initial name comparison identified 82 files without current prompt-derived
names. The user has since clarified their intended disposition:

- 80 older `NeutralBase` files under `female/<Hero>/1_Alpha/2_Bare/neutral-base`:
  four Qwen and four FireRed names for each of ten female heroes. The
  user confirms these are **true orphans for cleanup**. The corresponding
  Angelica folder was empty at inspection.
- Two older Angelica `Alpha_2_Bare` files, one per engine, under `2_Bare`.
  Neither had a repo workflow copy at inspection. The user confirms **both
  are fine and must be retained**; lack of a current prompt is not a reason
  to remove them.

Forty of the 80 `NeutralBase` files have matching stale FireRed repo workflows;
their parsed JSON graphs compared equal to those repo copies, ignoring JSON
formatting. The other 40 Qwen files were not checked against historical source
or content. The user's clarification, not the graph comparison alone,
establishes their intended disposition. A repo-wide name comparison found 84 FireRed
`NeutralBase` repo workflows without current prompt names: 40 Angel Primes,
40 Drakn Sisters and four Sovereign Females. This does **not** establish
whether those files are present in the other workspaces.

For context only, outside the audit scope the workspace contained 53 JSON
files in `zz_shots` and `zz_Snaps`, 73 in `zz_Candidates`, 12 top-level
template copies and 14 top-level capture-named files. These are not orphan
findings.

## Why the locations differ

1. The art prompt generator writes to each card's `output` path. The current
   [art layout rules](../../tools/generators/art_layout.py) infer phase and
   family from stage, identifiers, components and sometimes tags. The
   [validator](../../tools/validators/validate_data.py) checks that the
   card's physical folder **and** its `output` match those rules. Thus the
   observed 8,916 folder matches are enforced agreement, not proof that any
   newly chosen physical directory is automatically accepted. Hair and
   motion have different handling; video has its own
   [animation output logic](../../tools/generators/gen_animation.py).
2. The [workflow prompt index](../../tools/workflows/comfy_workflows.py)
   records prompt directories and adds the separate output subsection to
   the SaveImage or SaveVideo prefix. Repository workflow files are indexed
   in flat engine/group/hero folders by filename.
3. `workspace_subdir` reads that saved output prefix to determine the
   workspace folder. `deploy` uses it for **new** workflows; for an existing
   name it patches the file in its current location. It does not relocate it.
   This explains the coexistence of flat existing files and newly created
   subsection files; the observed 73 were FireRed files.
4. `tidy` also uses the output-prefix-derived directory. Its read-only preview
   proposed **6,569 moves** across the workspace. Its destination rule would
   also move files that are already in the desired prompt folder into
   image-prefix subsections. Do not apply that preview as a fix for the
   user's clarified placement.
5. `status` indexes by filename regardless of folder and compares prompt and
   output-prefix values. It can report `aligned` even when the workflow file
   is in an old directory. Duplicate names are indexed with the first match;
   a placement audit must inspect every physical copy rather than rely on
   this single-name index.

The previous assistant response overstated the source-folder finding by
calling it mapping-free, and described Angelica's `neutral-base` folder as
deleted. The folder was actually present but empty at inspection. The
previous response also implied hand-dropped files are automatically protected:
files placed by hand inside `female` or `male` are **not** necessarily
distinguishable from generated files merely by name or location.

## New assembly: current path and friction

The user wants a valid new assembly JSON under `data/art/_sets` to flow through
prompt and workflow generation and deployment without bespoke code or mapping
work for each new component, alias or family. This refers to **assembly cards**:
reusable definitions and components under other `data/art` directories do not
generate standalone prompts. It does not imply that every random JSON is a
workflow or that adding a file alone currently starts a background process.

Today the path is:

1. A card names its identity, template, stage, prompt `output` and components.
   The [art-card schema](../../data/art/_schema/art-card.schema.json) requires
   an explicit `output`. The validator also checks references, uniqueness and
   layout. Schema validity alone does not guarantee these cross-file checks.
2. The prompt generator discovers cards recursively in `_sets` and writes each
   declared output. There is no per-card registration list, but the output
   path must agree with the physical folder and current inferred layout rules.
   Some family rules depend on named patterns, component tags or explicit
   lists; `phase_path` translates families to phase folders. For example,
   Alpha pose suffix recognition and family-specific outfit handling affect
   placement. A new arbitrary family is therefore not guaranteed to validate
   without a rule change.
3. The workflow generator scans prompt files, parses stage and family from
   their directories, constructs engine-specific names, chooses templates and
   inputs, and creates repo graphs with `--create`. This discovery also has
   filters: prompt stems must start with the hero name, groups can be skipped,
   engine/stage rules apply, and default FireRed creation without a stage or
   class filter is restricted to configured classes and exceptions. First-shot
   photo recognition has its own naming rules. A valid art card alone is not
   proof that every desired engine or input role will be selected.
4. Deployment selects configured homes, patches existing files in place and
   places new ones using the image prefix. Planned or unavailable workspaces,
   staged-scene holds and explicit workspace acceptance remain relevant.
   `refresh.cmd` runs the Qwen hero loop, `refresh-firered.cmd` the separate
   FireRed loop, and `animate.cmd` the MiniMax loop. `refresh-group.cmd`
   generates Qwen and MiniMax, but not FireRed. These launchers do not provide
   a single all-engine end-to-end operation, and their prompt step writes even
   with `--dry-run`.

The necessary operations are still validation, prompt composition, graph
construction and workspace publication; combining their **operator steps**
does not make the transformations disappear. The maintenance issue is where
the system must repeatedly infer or translate the same folder and stage
information, not the fact that a prompt and a graph both exist.

## Options for review

### A. Keep repo workflows flat; derive deployment from source/prompt location

Use the indexed source or prompt directory as the normal workspace placement,
separate from the SaveImage prefix. This is the smallest apparent change to
repo storage and keeps the existing 6,795 correctly placed files where they
are. It still needs an explicit source association for each workflow,
including flows, video, stale generated graphs and missing/ambiguous prompts.
Missing or conflicting associations should be reported, not guessed.

Using the prompt directory alone preserves today's verified art-card/prompt
alignment, but does **not** by itself make a new art-card directory
authoritative: the current validator and mapping still constrain that
directory. It removes the use of image-output subsections as a deployment
translation, but does not remove `family`, `phase_path`, `parse_dirs` or the
card's explicit output field by itself. Existing refresh steps also remain.

### B. Preserve source folders in repository workflow storage

Store generated graphs in a tree reflecting the source/prompt structure,
making placement inspectable without reading the image prefix. This is more
visible and a relative repo folder could directly supply normal placement.
It may reduce one lookup at deployment, but does not by itself remove upstream
family mappings, input/stage interpretation or the separate commands.
Flat repo discovery and its consumers would need changes; migration, duplicate
names, compatibility and ignored FireRed graphs require analysis.

### C. Generate a placement index or manifest

Keep the repo flat and emit a mapping from each generated workflow to its
source and intended workspace-relative directory. This makes provenance and
ambiguity explicit and could support orphan reporting, but adds lifecycle,
staleness and recovery requirements. It adds a maintained artifact rather
than inherently removing translations or operator steps; it is not necessary
merely to mirror a reliably available prompt path. Its value would be explicit
provenance, collision and move handling, if simpler direct discovery cannot
meet those needs.

### D. Make the assembly folder the workspace placement authority

Treat the card's path below its group/division/hero as the normal phase/family
path for the workspace workflow directory. Keep generated prompt and workflow
storage flat/stable rather than deriving their directories from that family
path. Retain deliberate filenames and the separate image-output subsection
rule. Where needed, carry the card's explicit stage and other semantic
information forward rather than reconstructing all of it from names and
folders.

This is the option with the strongest potential to **remove recurring family
classification for placement**, reduce duplicate path declarations and make
new families and aliases data-driven. A new valid assembly in an existing
supported stage could then use a new family folder without adding a family
lookup just to place it. Stage/template/engine eligibility, configured
workspace routing, input selection and collision validation are still real
requirements; a new engine, phase or behavior may legitimately require
configuration or implementation. This is a proposed direction, not a proven
drop-in replacement.

In particular, `parse_dirs` and family values also support stage selection,
template choice and input roles; some current behavior distinguishes families
such as `alpha/bare` and `alpha/outfits`. Removing all mapping at once would
change behavior. Preserve those semantics through explicit stage/role data or
a smaller compatible rule, and retain phase and reference validation. The
current scaffolds and animation generator also use layout helpers. A migration
must identify all consumers and keep manually curated files, special paths,
flows and video sources working.

The `output` directory could eventually use a stable flat namespace by
default, but its filename and any legitimate explicit exceptions need a
defined contract first. Making that field optional or changing its interpretation
requires schema, validator, generator, scaffold and compatibility changes;
no existing hand-curated JSON should be bulk rewritten merely to get there.
Source JSON moves also have references such as `poseSource` and animation
`source.artCard`; source relocation must update and validate those references.
Renaming a prompt or workflow has a different impact from moving its folder
and requires explicit collision and stale-output handling.
The approved image-subsection algorithm should stay separate: because it
compares sibling prompt names, adding or moving a prompt can affect existing
subsection labels. Preview those prefix changes as well as file placement;
do not assume that a new alias has no effect on existing outputs.

### A single operator entry point is a separate improvement

Any option can be paired with one supported, scoped orchestration command:
discover changed or selected valid assemblies, validate, generate prompts,
make the intended engine graphs, preview destinations and then publish to
configured homes when expressly authorized. It should report skipped engines,
missing inputs, unsupported stages, unavailable homes and staged holds, not
silently report success. It must protect manual work and offer a genuinely
read-only preview, collision checks and recoverable workspace changes.

This reduces repeated commands, not the necessary internal transformations.
It is a proposal, not an existing launcher or permission for automatic
workspace writes; whether a future operation needs a separate apply/approval
gate is a policy decision. A new `.json` file alone does not currently trigger
generation or deployment. To achieve a literal no-command experience, a future
watcher or other trigger would also be needed; a one-command loop is simpler
but still has to be invoked. A change to a shared template or component would
need to discover affected assemblies, not just newly added JSONs. Neither a
trigger nor unattended publication is approved by this audit.

### Comparison and suggested direction

| Choice | Placement mapping removed or reduced | Extra maintenance | Meets new-family goal alone? |
| --- | --- | --- | --- |
| A: prompt index | Stops deriving normal deployment folders from image output. Upstream family/path mappings remain. | Source-to-workflow matching and exceptions. | No. |
| B: mirrored repo folders | Repo-relative folders can replace one deployment lookup; upstream mappings remain. | Repo migration and updates to flat-index consumers. | No. |
| C: manifest | May replace repeated lookup with explicit provenance; does not inherently remove upstream mappings. | Manifest generation, versioning and stale-state handling. | No. |
| D: source-folder authority with flat storage | Can retire placement-specific family inference and duplicated folder declarations where consumers are migrated. | Transition of schema, validator, scaffolds, prompt storage and consumers; preserve semantic rules and exceptions. | Potentially, within supported stages and configured routing, after implementation and testing. |

**Preferred direction for further design:** D with stable flat generated
storage, as clarified by the user. An automatically derived association can
connect each generated workflow to its actual assembly folder; the prompt
storage path is not a placement authority. B or C are not prerequisites.
Pair it with a genuinely previewable orchestration path rather than claim
that a placement change alone solves generation. Compare the
actual removable branches and affected consumers during design; do not promise
a line-count reduction or remove validation without preserving its invariants.

Any approach must preserve current SaveImage/SaveVideo prefixes, input and
manual graph settings, engine and home routing, staged-scene rules, and the
special treatment of curated, shot, candidate, final and test files. The
same placement helper is also used by candidate/final operations; changing
it blindly would affect more than normal deployment. Confirm stage-first and
single-hero workspace layouts and output namespaces separately.

## A conservative orphan and relocation approach

Start with a read-only inventory restricted to the requested workspace trees.
List each physical path, generated-name/source match, current and proposed
folder, collisions, and whether the file differs from its known generated
counterpart. Distinguish stale repo graphs from workspace-only files and
unknown/manual files; retain the two Angelica files explicitly and flag other
ambiguity rather than infer deletion authority.

The existing `cleanup --orphans` is match-scoped and moves eligible files to
backup, but excludes names still present in the repo. Consequently the 40
stale FireRed repo-backed names are not automatically equivalent to its
orphan candidates. Its existing protection rules also cannot prove that a
plain generated-looking file in `female` or `male` was not edited by hand.
The user has classified the 80 Angel Primes `NeutralBase` files as orphans,
but this clarification alone does not approve an unpreviewed cleanup, stale
repo-graph removal or changes in other workspaces.

Before any later move or retirement, review exact paths and intended
dispositions, refuse collisions, preserve workspace edits and backups, and
verify the resulting file inventory. Empty directories can be assessed
separately after moves; `zz_` and top-level material remain outside this audit.

## Remaining review and gates

- Review the source-folder-authority implementation and exceptions, including
  animation and alternate flows, without silently changing output prefixes.
- Preserve the two accepted Angelica files; preview exact `NeutralBase`
  cleanup paths and backups separately. Identify other intentional hand-placed
  or edited files inside audited trees without treating absent prompts as
  automatic removal approval.
- Design location-aware status/preview and targeted tests for both existing
  and new workflows, duplicates, collisions and protected content.
- Preview any proposed reconciliation for Angel Primes first; separately
  inspect and authorize affected other workspaces. No implementation, relocation,
  deletion, rendering or additional deployment occurred as part of this audit.
