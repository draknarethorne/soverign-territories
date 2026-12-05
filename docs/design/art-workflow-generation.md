# Source-driven art workflow generation: proposed design

**Status:** Proposal for user review, updated December 3, 2026. This is not
the current runtime contract or authorization to implement, migrate, deploy
or remove files.
The [art-data reference](../../data/art/README.md) and
[workflow runbook](../../workflows/README.md) describe current behavior.
The [source-driven art pipeline plan](../plans/2026-12-03-source-driven-art-pipeline.md)
owns the direction, ordered work and gates; the
[Angel Primes audit](../audits/2026-12-02-deployed-workflow-structure.md)
owns the observed snapshot.

## Desired outcome

Adding, moving or renaming a valid art or animation assembly under its
`data/art/_sets` or `data/animation/_sets` source root should flow through
prompt creation, eligible engine workflows and configured workspace placement
without a per-file code change, hand-maintained placement map or repeated
operator steps. New component and pose aliases must not need a placement
lookup update. This applies to assemblies, not every JSON under `data/art`
or `data/animation`: identities and reusable pieces are dependencies, not
standalone workflow requests.

The physical source folder is authoritative for the generated **workspace
workflow folder**. Workspaces select source subtrees, while one shared
source-relative layout determines the folder in every selected workspace.
Generated repository files should stay flat within a stable group/hero
namespace, so a source-family move does not cause
unnecessary tracked-file moves. Preserve established filenames unless the
source naming itself calls for a rename; Git may detect renames but does not
guarantee history continuity. The user accepts potential history loss where
automatic rename detection is not possible.

Use the **same output-prefix and dynamic subsection rules** for SaveImage and
SaveVideo, with media-specific node mechanics only where necessary. Output
prefixes organize rendered results, not workflow JSON placement; subsection
folders for generated results need not become workflow folders. Compare and
report any prefix changes introduced by aligning video with art or moving
sources. Existing rendered images and videos are not moved or deleted.

## Current state and proposed boundaries

| Concern | Current | Proposed direction |
| --- | --- | --- |
| Source discovery | Art and animation generators recursively discover their respective `_sets` assembly JSONs. | Apply the same source-driven discovery contract to both; validate schema, references and uniqueness before generation. |
| Prompt location | Art requires a nested `output` path checked against inferred family and source folder; animation derives an output or accepts an explicit override. | Stable flat group/hero prompt storage, independent of source family. Existing nested prompts require a planned one-time migration; do not describe them as already flat. |
| Repo workflows | Engine/group/hero files are flat and indexed by name. | Retain flat storage and stable names for art and animation, with collision-safe indexing. |
| Output prefixes | Art and animation derive logical output paths through different code; animation may infer a video family from its referenced art output. | Apply one shared prefix/subsection rule to both; preview differences and preserve existing rendered outputs. |
| Workspace routing | `homes` already selects groups and optional heroes, exclusions or stage classes; `accepts` supports copies on request. It is not a per-workflow list. | Select source subtrees per workspace; discover all eligible workflows under them without per-workflow workspace configuration. Review on-request copies and existing exceptions before retiring routes. |
| Workspace folder | New deploys and `tidy` derive it from image prefix; existing deploys patch in place, and single-hero and stage-first layouts can differ. | Use one source-derived relative folder for a workflow in every home; remove placement-only layout exceptions after migration and consumer review. |
| Automation | Separate prompt, Qwen, FireRed and video launchers; prompt generation in some previews writes. | One coordinated, genuinely read-only preview and repeat-safe apply; an enabled watcher or equivalent trigger supplies no-command operation and catches up after downtime. |
| Reconciliation | Status compares by filename and selected graph values; name absence is not proof of ownership. Backup receipts are not an inventory of deployments. | Record successfully deployed ownership, compare every physical copy and show placements, collisions, edits and unresolved stale candidates. Reconcile proven managed predecessors; do not infer ownership of unknown files. |

Flat prompt storage is the preferred target, **not an approved immediate
bulk move**. Inventory references, exact destinations and collisions first;
whether migration is one batch or staged compatibility is a review decision.
Existing `output` basenames and explicit names can preserve filenames while
directory semantics are redesigned. Schema/validator changes must precede
any new interpretation; never rewrite hand-curated character data merely to
satisfy a storage migration.

## Discovery evidence and remaining limits

A read-only scan of the current `data/art/_sets` JSON and its declared
outputs found 8,916 assemblies: all had an `output`, and all declared prompt
paths existed. Case-insensitive comparisons found no duplicate `artId`, no
duplicate prompt basename across this art-assembly set, and no collision for
the proposed `group/[division/]hero/basename` flat prompt namespace. There
were 1,104 assemblies with a top-level `poseSource`. A separate scan found
956 `data/animation/_sets` JSON files, all with `source.artCard` and a
nonempty `animId`; their IDs also had no case-insensitive duplicates. This is
a snapshot of the working tree, not a validator result or a guarantee for future
files. It excludes video-derived prompt names, flow variants, manual and
retained prompts, generated graph collisions, path-length/reserved-name
issues and other machines; inventory those before migration. Current art-card
validation checks output uniqueness but does not establish a global
case-insensitive `artId` invariant.

The existing deployment routes can have multiple homes: Drakness is routed to
both Drakn Sisters and Drakness. `home_workspaces` matches group/hero rules
and `selected` also applies command filters; individual workflows are not
enumerated in workspace home configuration. `workspace_subdir` uses image
prefixes and has single-hero and stage-first branches. A successful record
in one home must not mask a failed or unavailable other home. Staged scenes
and planned or skipped groups retain their current eligibility rules unless
separately changed.

## Phase-zero animation source organization

The user selected source reorganization, not a video placement exception.
Before implementing the unified pipeline, inventory every animation assembly
and organize `data/animation/_sets` into group, optional division, hero,
phase and meaningful family directories, consistent with the art source
structure. The source folder itself expresses the intended workflow
destination. For example, a video intended for
`drakness/7_Video/themes/` would have its assembly under
`data/animation/_sets/drakn-sisters/drakness/7_Video/themes/`; that family is
illustrative, not a classification of all existing cards. Derive and review
the actual old-to-new map from the cards and their intended families; do not
infer uncertain classifications from filenames and silently move them.

### Selected layout and naming (implemented locally, 2026-12-04)

The user selected these rules in Q&A, and all 956 cards now follow them:

- **Placement.** A card sits in the same hero folder as the art it animates:
  `data/animation/_sets/<group>/[<division>/]<slug>/7_Video/<family>/`.
  - The family is that art's `5_Scenes` subfolder path, such as `glamour` or
    `themes`.
  - It is `poses` for Alpha pose clips.
  - Otherwise it is the art's stage folder, such as `brand`.
- **File name.** The file is `<slug>-video-<tail>.json`. The tail is the art
  file stem without the slug and its first stage word. When one art card has
  several clips, the tail also adds `-<kebab(name)>`. The shared
  `art_layout.video_card` helper derives this, and the scaffold uses it.
- **Prompt and workflow.** The folder and file name decide the prompt path:
  `prompts/<group>/[<division>/]<Hero>/<dirs below slug>/<Hero>_Video_<Pascal(tail)>.txt`.
  The workflow is `<Hero>_MiniMax_Video_<Pascal(tail)>`.
  - Hero is the art card's hero folder, because 10 drakn-bound slugs do not
    Pascal-case to their hero folder name.
  - Cards carry no `output` override; the validator rejects one.
  - The validator also rejects a card outside `<slug>/7_Video/`, and a card
    whose `source.artCard` belongs to another hero folder.
- **SaveVideo prefix.** The prefix gets the same subsection rule as image
  stages, so a clip is saved under its own subsection folder. For example,
  `drakn-sisters/Drakness/7_Video/glamour/StagedEnchantedEvening/`. A clip
  can have its own subsection, as 3QR/3QG do.

The migration kept curated content byte-equivalent except for `animId` and the
removed `output`. The regenerated prompt text is unchanged. Only the repo
workflow `filename_prefix` values changed; graph inputs did not. Deployed
workspaces were not changed, and replacing their old-named video workflows
needs separate authorization.

## Proposed workspace selections and common layout

The user wants a workspace to select a higher-level set or character source
folder, not choose individual workflows for that character. For example:

| Workspace | Illustrative selected subtree under `data/art/_sets` |
| --- | --- |
| Drakn Sisters | `drakn-sisters/` |
| Drakness | `drakn-sisters/drakness/` |

Both selections include eligible Drakness assemblies. For each, take the
physical source directory **relative to the group root**, retaining its
actual spelling and directory nesting even when the selection starts at the
hero. An assembly under `drakn-sisters/drakness/0_Edit/background/` would
land under `drakness/0_Edit/background/` in both workspaces. The generated
workflow filename may differ from the source filename. Do not translate hero,
phase or family folder names or infer folders from workflow names, output
prefixes or workspace-specific rules. Validate case-insensitive collisions
and filesystem constraints; do not silently merge or redirect conflicting
paths. A workspace selecting multiple groups must report any collision caused
by their group-relative paths rather than introduce a hidden mapping.

This is the user's selected direction for art and animation assemblies,
replacing the earlier example that capitalized hero names in the destination. Existing
workspace paths may differ and require a separately reviewed migration. The
group root is the common layout boundary; choosing a subtree only limits
scope and does not change that boundary.

Selections are configuration of **scope**, not a list of workflow names.
Adding a valid, supported assembly anywhere under an already selected subtree
must discover its eligible variants and send them to every enabled matching
home, without a new route, mapping, per-workspace selection or separate
generation/deployment step. Normal assembly authoring and valid dependencies
are still required. One coordinator handles the necessary underlying work;
an enabled trigger supplies no-command operation after authorization.

Overlapping selections in the same workspace must produce one intended copy
per variant, while selections across workspaces produce independently tracked
copies. If a selected subtree itself moves or is renamed, the selection must
either follow a proven stable association or visibly report that it needs
updating; ordinary file moves within a selected subtree need no route edit.
Do not silently redirect a selector to an unrelated reused path.

Global engine/stage support and staged holds remain distinct from workspace
selection; the user is not asking for different per-workspace workflow
choices for a selected character. Existing staged, excluded and special
material must be inventoried and any changed eligibility separately agreed.
Apply the same selected group/hero scope to both source roots using their
group-relative paths; animation routing must not require a separate
per-workflow mapping or an art-card association when none is required by the
source contract. Validate any declared `source.artCard` as a dependency.
Reference-only, manual and curated files do not become automatically managed
by virtue of their location.
On-request copies and currently configured exceptions also need an explicit
compatibility decision before any existing behavior is removed.

## Proposed processing record and compatibility boundary

Resolve a record from each source before generation. It carries source kind,
stable identity, actual source-relative group/division/hero/folder, declared
stage and output basename, logical prompt/output directories, dependencies,
and zero or more eligible engine/flow/workspace variants. This record is
derived afresh; it is not a manually maintained placement table. A video
record also carries its animation source and any declared art-card association.
The common workspace layout derives from the source path, not the image prefix
or the depth at which an individual workspace selected its subtree.
Phase 0 reorganizes animation sources so this same literal-source rule
expresses their intended video folders. Neither a referenced art output nor
an inferred `7_Video` mapping is a separate placement authority. Video
records still need their own animation identity, declared dependencies and
media-specific generation details; these do not change the common rules.

**Important:** physical flat prompt storage cannot simply replace nested
paths in current code. `prompt_index` reads stage and family from those
folders, excludes some shared reference prompts and builds the image prefix;
`is_text_item` also inspects physical prompt path components. The subsection
algorithm groups by logical output directory and uses family directories for
fallback labels. Flattening first would lose those semantics or regroup
unrelated siblings. `gen_animation.output_path` uses the art card's declared
output to infer video family; animation `source.artCard` and `poseSource`
are physical references. Reference recipes also bind named nested prompts,
including a retained legacy prompt. Generator cleanup currently considers
all text files in touched directories, so a partially filtered run in a flat
hero directory could incorrectly flag unrelated prompts.

Recommended transition: keep existing declared `output` basenames and treat
their old directory components as **logical compatibility metadata**, not
the physical prompt storage location. Carry those components through the
processing record for existing stage, family, text-template and prefix
compatibility, including the original sibling grouping. Use it to compare
existing results while replacing divergent video-prefix inference with the
common prefix/subsection rule; it must not become a permanent alternative
placement authority. Place workspace JSON using the actual assembly folder.
New cards still provide valid
source data and naming, but need no per-file placement mapping. Design and
validate the exact handling of a new or explicitly changed `output`, including
source moves and image-prefix changes, before implementation. This separates
the two paths rather than silently changing the meaning of existing data.
Reference consumers and cleanup must migrate to the resolved records or
explicitly retained bindings; a partial run must never treat an entire flat
directory as its owned output set.

For folder-only moves the declared logical output can remain unchanged even
when it names an old source folder: the validator must deliberately permit
that in the new contract. This is a proposed change, not current validation.
If source paths referenced by other cards are changed, resolve or report those
references separately; moving a file alone does not currently fix them.

## Deployment inventory and identity

**Recommended model, subject to review:** a versioned authoritative inventory
per actual workspace, stored under its `.sovereign` metadata area outside the
workflow tree, plus an aggregate read-only master view across selected
workspaces. This keeps ownership with the files and avoids making a shared
repository or a single machine's local cache the authority for other
workspaces. An alternative is one central persistent manifest, but it needs
shared storage, per-workspace isolation and coordinated multi-machine writes;
the choice remains open. The aggregate view is not a second editable mapping.
Location, backup/restore and migration of the metadata must be finalized
before an apply.

Each current entry should identify:

- workspace identity and verified workflow root, manifest schema and revision;
- source kind and stable source ID, current source path and any reviewed
  predecessor association; engine, flow and generated name;
- actual relative installed path, last successfully installed byte hash,
  graph/managed-field fingerprints or baseline sufficient to detect edits,
  and generated graph/version or source fingerprint;
- how ownership was established, successful transaction ID, and verified
  backup/recovery receipt where applicable.

The inventory describes **last successful state**, not current desired
placement: always recompute that from the source and routing. A source kind
plus case-insensitively unique stable ID, engine and flow identifies a
generated variant; workspace identity distinguishes each deployment. Current
art `artId` is a promising stable ID for file/folder moves, but a new
validator must enforce its uniqueness and scope before it can be relied on.
Animation `animId` is the analogous candidate; validate its uniqueness and
contract separately rather than assuming it shares the art-ID namespace. A
path-only filename rename with the
same ID can be recognized; if both the ID and name change, neither a matching
filename nor a content similarity alone proves continuity. Git rename hints
or content comparisons can suggest candidates for review, not authorize
automatic retirement. An explicit reviewed association can supply evidence.

Bootstrap is a separate, previewed adoption, not a scan that silently claims
everything with a generated-looking name. Compare all physical copies against
current sources, graphs, backup receipts and protected exceptions; present
the exact proposed adoption set and evidence for user approval. Existing
receipts support recovery but are not proof that every current file is owned.
After adoption, an operation's own verified deployment supplies future
ownership evidence. Keep unknown files, including in normal folders; do not
require the user to place manual work only under `zz_`.

### Classification and proposed default actions

| Observed state | Proposed action after scope and feature approval |
| --- | --- |
| New valid variant, vacant target | Create, verify and record it; no per-file adoption needed. |
| Managed, same target and expected managed fields | Patch or replace according to the chosen deployment policy; back up any changed existing graph first. Preserve unowned graph edits and selected input under patch semantics. |
| Managed, same ID but new source folder or proven new name | Write/verify the intended managed result, back up and reconcile the recorded predecessor, then record the new location. Do not remove the predecessor unless its current state and ownership pass the transaction checks. |
| Managed, but fields or structure changed since last install | Report which fields differ. Preserve unrelated manual edits in patch mode; conflicting managed-field edits or an unsafe merge block that item pending the chosen policy. A byte hash alone cannot tell these apart. |
| Target occupied by unknown file, duplicate copies, an unexplained state or another owner | Report every path and block the affected target; neither overwrite nor choose the first match. Independent nonconflicting items may proceed. |
| Unknown old file or ambiguous rename | Report and retain it. A safe new target may still be created; it does not transfer ownership of the old file. |
| Recorded source removed or route no longer selected | Report managed stale/retirement candidate; default to retain until a separate reviewed retirement policy and scope are approved. A missing source, temporary partial scan or offline home is not proof of an intended deletion. |
| Invalid source, missing reference, unsupported route, unavailable workspace or corrupt/missing inventory | Explicitly report and hold affected work; never replace the inventory with an empty one or claim success. Bootstrap is explicit, not a fallback from corruption. |

This permits automatic replacement and relocation of proven managed
predecessors without turning unknown orphan cleanup into an automatic delete.
The user-identified 80 `NeutralBase` files require a reviewed, separately
scoped cleanup; the two Angelica `Alpha_2_Bare` files must remain. Repo-backed
stale graphs also need separate analysis: the existing workspace orphan
command excludes names still present in the repo.

## Transaction, concurrency and recovery proposal

Use one recoverable transaction per workspace item, with an explicit overall
batch report rather than pretending multiple workspaces are atomic:

1. Read-only preflight inventories **all** copies and conflicts, resolves
   desired paths, records current hashes and manifest revision, and shows
   exactly what would change, including graph fields and image prefixes.
2. On approved apply, acquire an exclusive workspace-scoped lock shared by
   all participating tools and machines, re-read state and revalidate the
   revision, source and destination immediately before mutation. Fail on
   unsupported locking/shared-storage guarantees, reparse-point escapes,
   path collisions or stale preconditions. Never silently break a stale lock.
   ComfyUI and manual editors may not honor this lock: use an evidenced
   exclusive-access strategy or require those writers to be paused for apply;
   a cooperative lock and hash recheck alone do not eliminate their races.
3. Persist an operation journal with operation ID, paths, before/after hashes,
   intended manifest revision and recovery state. Back up every existing file
   to be changed or removed using verified workspace-local copies and durable
   receipts before mutation. Stage the resulting graph on the destination
   filesystem; validate it and atomically install it where supported.
4. For a move, verify the new result first; re-check the old owned file and
   its verified backup before removing that predecessor. Atomically replace
   the manifest only after the installed state matches the intended record;
   mark the journal committed last. Never replace an unrelated destination.
5. On interruption, compare the journal, manifest revision and actual hashes.
   Complete an unambiguous recorded transaction or restore its verified
   backup; if any file changed externally or evidence is incomplete, stop
   and report exact manual recovery steps rather than guessing. Missing or
   corrupt journal/manifest, failed backup, write or verification must not
   produce a successful receipt.

The existing workspace backup helper already verifies hashes, rejects
collisions and reparse points, and records receipts; extend/reuse it only
where its actual guarantees fit. The reference-execution lock and atomic JSON
writer are examples, not proof of cross-machine locking or durable
multi-file transactions. Validate Windows filesystem behavior and the actual
shared storage before claiming those guarantees. Two machines with separate
workspace copies need separate inventories and catch-up, not a shared record
that claims both are synchronized. A portable workspace copy must preserve
its metadata or undergo explicit re-adoption.

Before enabling ownership-based reconciliation, inventory the existing
deploy, tidy, cleanup, input/reset and other workspace writers. Integrate
each applicable writer with the same lock/journal/inventory, or make it
explicitly refuse managed targets; otherwise a legacy command could bypass
the new ownership and recovery guarantees. External editor changes remain
detectable drift, not an implicitly successful managed deployment.

## Dependency and automation design

The initial reliable implementation can rescan the approved scope and compare
source/dependency fingerprints on each enabled trigger and startup. This is
simpler and safer than promising an incremental dependency graph before its
coverage is proven. Dependencies include identities and linked gameplay
cards, templates, studio/group/stage settings, defaults selected by stage,
components and transitive `extends`, `includes` and `varsFrom`, `poseSource`,
animation art cards and video pieces, plus workflow templates/configuration.
Changes affecting sibling image-prefix grouping must also be compared.
Measure scan cost before optimizing; if incremental tracking is later added,
unknown dependency changes must force a safe full rescan rather than being
silently missed.

Existing path references are the main limit on a fully automatic source move:
`poseSource` and `source.artCard` can still point to the old path even when
the moved assembly keeps its ID. Recommended investigation is a stable-ID
reference form resolved from the current source index, with a reviewed
compatibility/migration for existing path references. As a transitional
alternative, a durable, automatically derived prior-path-to-ID history could
resolve a known move, but it needs a shared, portable source history separate
from any one workspace's deployment inventory. It must reject path reuse,
multiple claimants and unproven associations, and must not silently resolve a
reference to a different file. Either approach changes the reference contract;
neither is implemented or approved. Until that is solved, a moved referenced
assembly is held with a specific error, not represented as fully automatic.
The existing `art_refs.py` can inform a reviewed path migration, but rewriting
curated source files is not implied by this proposal.

One supported coordinator should expose preview, apply and check; a watcher
or scheduled equivalent may call the same reconciliation after a scope is
explicitly enabled. Debounce saves and require parse/validation and a stable
input snapshot; recheck source hashes before commit. Report failures and
offline workspaces persistently, retry only after state is re-evaluated, and
perform startup catch-up. Do not run competing writers. The trigger choice,
scope and approval for unattended shared-workspace writes remain user
decisions; neither this proposal nor a preview starts a watcher.

## What simplification can actually remove

The intended end state is to remove workspace- and workflow-specific
**placement** logic and the obsolete configuration entries, files and
translation tables that exist solely to support it. This is required cleanup,
not merely an optimization to consider. Inventory and trace every consumer,
replace shared behavior where needed, then remove the obsolete parts as part
of the phased work with regression evidence. A configuration file containing
other live settings is edited surgically, not deleted wholesale. Source
subtree selections, engine/input semantics, ownership records and safety
controls have different jobs and are not per-workflow placement mappings.

| Candidate | Expected benefit and boundary |
| --- | --- |
| Use the source record for normal deployment and tidy placement | Removes their reliance on parsing SaveImage/SaveVideo for **placement** after all normal-placement consumers migrate. Share the output-prefix and subsection rules for image and video results. Curated, test, candidate and final consumers need separate tracing or adapters. |
| Replace filename-only indexes with collision-aware records | One derived index can serve generation, status and reconciliation; it must retain every physical copy and all engine/flow/workspace variants. It cannot replace ownership evidence. |
| Coordinate generation/deployment through one interface | Removes repeated operator sequencing for an enabled scope; underlying prompt, engine, video, graph-patch and route steps still exist and can be reused. Do not claim a watcher eliminates them. |
| Replace workspace home/layout special cases with source-subtree selection and one common path | Removes the need to configure individual workflow choices or maintain a separate single-hero placement convention. Existing homes already select groups/heroes; trace stage rules, exclusions and on-request copies before claiming their routing code or configuration can be removed. Per-workspace ownership, recovery and availability records remain necessary. |
| Remove discovery and routing bottlenecks for new assemblies | Trace prompt output declarations, hero discovery, validation, engine/flow selection and dependency resolution end to end. Replace per-file or duplicate placement configuration where proven redundant; retain required schema data and genuine stage/input semantics. Identify concrete deletions only after consumer inventory. |
| Retire placement-only path checks and mappings | The current validator's source/prompt folder equality and placement use of `workspace_subdir` become candidates after a compatibility transition. `art_layout` also serves stage/family, input selection and video; it is not wholesale dead code. |
| Flatten prompt storage | Reduces future Git path churn but requires a one-time migration, collision checks and consumer/cleanup updates. It is not intrinsically needed for source-driven workspace placement and can be staged separately. |

## Source-to-destination flow

1. **Discover and validate.** Read each assembly's actual group, optional
   division, hero slug and folders under the slug, plus the card's declared
   identity, stage, template and components. Verify schema, referenced inputs,
   unique identities/outputs and valid workspace routing. A file being copied
   must be complete before processing; report malformed or conflicting data
   without silently substituting another card.
2. **Resolve one processing record.** Resolve the identity and stable
   prompt/workflow names using the existing output name and explicit source
   data, not a manually maintained family-to-folder table. Carry the actual
   source-relative folder and stage forward through this run. An in-memory
   lookup may associate a graph with its assembly; it is derived from current
   source, not a second authority for where the file belongs. Detect
   ambiguous associations before applying changes.
3. **Generate.** Compose the prompt from the selected identity, reusable
   pieces and template; select eligible Qwen/FireRed/MiniMax graphs and inputs
   using supported stage/engine semantics. Put the prompt and graph in stable flat
   repository locations. Preserve input selections and hand edits according
   to existing patch behavior, and surface unsupported stage, engine or input
   conditions. Do not equate every valid card with every engine.
4. **Place in workspace.** For a normal generated workflow use the common
   source-relative hero and phase/family path, not
   `SaveImage`/`SaveVideo`. In a shared Angel workspace, for example,
   `.../angel-primes/female/angelica/0_Edit/background/<card>.json` maps to
   `female/angelica/0_Edit/background/<workflow>.json`; a workspace selecting
   only Angelica receives that same relative path, not a flattened
   single-hero layout. Migrating existing differing layouts requires review.
5. **Observe and reconcile.** Show expected and actual paths, new/updated/
   moved/unchanged/blocked/skipped files, duplicates and input/prefix changes.
   Apply only inside an explicitly enabled scope with backups and recovery.
   Run a post-check and report partial failures; do not report success when a
   configured home or intended engine was skipped.

Example: moving an otherwise unchanged assembly from `2_Bare/bare-base` to
`2_Bare/base` should change its intended workspace folder, not the stable
generated prompt or repo-graph path. The output prefix follows the shared
image/video rule; compare any difference without moving existing outputs. A
new `3QR`, `3QG` or other alias must not require adding its spelling to a
placement table.

## Add, move, rename and dependency changes

| Change | Desired processing | Safety condition |
| --- | --- | --- |
| New valid assembly | Automatically create the eligible prompt and workflows and place them in configured, enabled homes. | No name/path collision, missing dependency or unsupported policy; report each hold. |
| Same-identity source move | Recompute workspace placement from the new physical folder; keep generated paths stable. | Verify identity and destination, preserve workspace edits, back up before moving; no implied image move. |
| Rename with a proven association | Generate the new name and reconcile the known predecessor with a previewable receipt. | Stable identity or other independently proven evidence must establish the association; preserve references and edits. |
| Rename with ambiguous identity | Generate/place the new valid item if safe and report the old item separately. | Never guess that an old file is disposable; the user accepts possible Git history discontinuity, not silent removal of manual work. |
| Changed shared piece, identity or template | Regenerate affected assemblies and eligible graphs. | Discover dependents, preserve ordering and hand-curated sources, report missing/ambiguous references. |
| Removed source | Report potentially stale generated and workspace files. | Absence alone does not establish ownership or approve retirement; a proven managed predecessor of a recognized move is different from an unexplained removal. |

Some source references use physical paths, including `poseSource` and video
`source.artCard`. A move/rename must not pretend those references automatically
resolve: a reviewed safe reference-update mechanism or explicit unresolved
error is needed. Stable IDs, prior receipts or Git rename information may help
associate changes, but their sufficiency and persistence are design decisions;
there is no reliable universal inference from two unrelated names alone.
Failure to match a predecessor must not prevent a nonconflicting valid new
workflow from being generated, but it must not delete an old candidate.

## Semantics that must survive simplification

- Placement is not input selection. Today's family and name logic also chooses
  first-shot photos, Prime/bare inputs, templates, stage classes and engine
  eligibility. Replace only placement inference where safe; preserve semantic
  distinctions through existing rules or an explicitly designed alternative.
  Do not require per-file family mapping merely to deploy a normal new card.
- Preserve prompt section order and intentional repeated anchors. Avoid tests
  that freeze editable production prose; use fixture text and stable structural
  assertions for behavior.
- Apply the same subsection naming and output-prefix rules to image and
  video, independently of workflow placement. Because subsection naming
  considers sibling names, a new/moved prompt may alter another item's
  calculated prefix: compare and surface that effect.
- Preserve intended home/accepts behavior, multiple homes, engine/stage
  filters, staged scene holds, `zz_`, curated/test/shot/final/candidate and
  reference-only material. Do not assume a hand-dropped generated-looking
  file in a normal folder is owned by automation.
- Video assemblies live under `data/animation` and can refer to an art card;
  alternate photo flows can produce multiple workflows for one prompt. Use
  the same discovery, selection, placement and prefix rules for both source
  kinds without forcing one assembly to have exactly one workflow.
- Filename-only indexes can hide duplicate physical files, and flattening can
  create new namespace collisions. Detect case-insensitive collisions as well
  as conflicting names, outputs, sources and workspace destinations.

## Automation, operations and failure recovery

The target is no extra per-file operation **after a user has enabled the
appropriate scope**. A long-running watcher or equivalent event trigger is a
candidate, not an installed service. On startup and after interruption it must
reconcile current sources with completed state, debounce partial writes, avoid
concurrent conflicting runs and provide visible errors/retry. Shared-component
changes must reach all affected assemblies. The durable state, if needed, is
for reconciliation and recovery, not an independently maintained placement
mapping.

Provide a genuinely read-only preview and a repeat-safe apply/check interface
through supported documented launchers. Define policy for enabled destinations,
staged scenes and unavailable homes before unattended publication. Never turn
review of this design into permission to watch, regenerate, relocate, clean up
or write to a shared workspace. Existing workspace-local backups and receipts
should be reused or extended to cover moves, interrupted operations and
verified recovery; errors and skipped work must be visible.

## Logging, progress and performance observability

Instrument the coordinator and expensive underlying work as part of
implementation, not as a later optimization project. Reuse existing logging,
receipt and launcher conventions where they fit; do not require a separate
service or new dependency. The contract applies to preview, apply, check and
any enabled trigger:

- Give every run a correlation ID and identify mode, scope, revision/config
  and start/completion state. Progress on the console names the current phase,
  completed/total units when known, elapsed time and workspace or engine when
  relevant. Unknown totals are labeled unknown, not invented. Noninteractive
  output remains readable; avoid a line per item by default.
- Measure monotonic wall-clock durations for discovery/validation,
  dependency resolution, prompt generation, workflow generation by engine,
  desired-versus-actual comparison, workspace backup/apply and post-check,
  plus the total run. Label skipped, failed or not-run phases; do not add
  overlapping parallel durations as though they were serial wall time.
  Include scanned/affected sources, generated variants and per-workspace
  new/updated/moved/unchanged/blocked/skipped/failed counts with clear units.
- Console summaries and structured, correlated diagnostic events identify
  holds and errors with phase, source/variant, workspace, reason and useful
  next action. Partial or unavailable homes must be visible individually;
  failed or incomplete runs must not report full success or return a
  success-shaped result. Surface logging/receipt write failures explicitly.
- Applied and unattended runs retain bounded, recoverable diagnostic and
  outcome records linked to their existing receipts; define retention and
  location before enabling automation. Do not log full prompts, workflow
  contents or unnecessary personal data. A genuinely read-only preview may
  print diagnostics but must not create log files, receipts or metadata.
- Capture comparable baseline and after-change timings using authorized,
  bounded representative work with identical inputs, scope, machine and
  comparable configuration, cache and concurrency. Record the exact revision
  and actual configuration for each measurement. Report sample size,
  failures and measured phases; do not claim a speedup or set a performance
  target without measurements. Observe first; tune separately and verify
  output parity. No benchmark or live workspace write is authorized by this
  proposal.

## Migration and acceptance

The [implementation phases and gates](../plans/2026-12-03-source-driven-art-pipeline.md#implementation-phases-and-gates)
sequence animation source organization, review, contracts, generation,
reconciliation, automation and removal, migration review, and rollout.
Instrumentation is introduced during
implementation; it is not deferred until rollout. The following acceptance
sequence describes the design evidence those phases must produce.

1. Complete the reviewed phase-zero animation source organization and verify
   its consumers; inventory source/output references, flat-name collisions,
   current engine eligibility, workspace copies and manual exceptions. Capture
   representative prefix/input/prompt baselines before changing a contract.
2. Propose schema and validator changes, prompt flattening and compatibility
   for existing `output` paths; show one-time Git moves, consumer updates,
   rollback and `git log --follow` limitations. The user reviews before a
   migration; avoid wholesale edits to curated assembly/identity wording.
3. Implement/test discovery, layout, generation and workspace placement with
   disposable fixtures. Compare old/new behavior for existing known families,
   flows, video, engines, namespaces and graph patches. Retire only branches
   and steps proven redundant after their consumers move.
4. Demonstrate add, move, clear rename, ambiguous rename, shared dependency
   change, collisions, partial write, watcher restart, duplicate copies,
   unavailable home, edited/manual file and interrupted recovery. Verify
   shared image/video prefix rules, reported differences and stable generated
   paths for a folder-only move.
5. Preview all physical Angel Primes `female`/`male` changes, including
   the audit's 80 user-identified `NeutralBase` orphans and two explicitly
   retained Angelica files. Other workspaces need their own inventories and
   separately approved scope. Automatically reconcile proven managed moves
   only under an approved policy; unknown or removal-only candidates remain
   untouched pending separate review.
6. With separate authorization, apply a reviewed workspace batch with verified
   local backup/receipt, check exact placement and preserved inputs/edits, then
   ask the user to inspect the actual workspace. Repeat for other approved
   workspaces. Passing fixtures or a preview is not human visual acceptance.

## Measurable implementation gates

- In disposable fixtures, a valid assembly added to an enabled supported
  source folder produces exactly one prompt and every eligible engine/flow
  variant in each selected home, or an explicit per-variant hold, without
  editing routing configuration or issuing a separate per-file command.
- Select the group in one workspace and its hero subtree in another; assert
  the same hero-relative destination in both, no unrelated hero in the
  character workspace, one copy for overlapping selectors, and independent
  reporting/catch-up when either home is unavailable. Test a new nested
  family and a new valid hero within a selected group without extra routing
  configuration; unsupported dependencies or policy must be explicit holds.
- Move an assembly across selected and unselected subtrees and verify desired
  homes are recomputed without guessing ownership or automatically deleting
  removal-only copies. Test selected-root moves/renames and ambiguous or
  reused paths: follow only proven associations or report the selection.
- A folder-only move with the same stable ID preserves flat prompt and repo
  graph paths, prompt content and graph input while moving each owned
  workspace copy to the source folder. Compare output prefixes under the
  shared rule and surface any intended changes. A rerun makes zero changes;
  unrelated manual and protected files are byte-identical.
- Test paired art and animation fixtures with matching source-relative folders:
  discovery, group/hero selection, workspace placement, output-prefix and
  subsection logic must follow the same rules without per-video routing or a
  placement exception. Assert concrete expected prefix and subsection values,
  including a grouping change, and verify any differing media node formats
  retain that same path. Include an animation without an art-card reference
  where supported, plus a declared invalid reference that must be reported.
- Cover renamed filenames with unchanged ID; changed IDs with and without a
  reviewed association; duplicate IDs, case-folded names/destinations and
  multiple physical copies; removed sources; missing references; and partial
  source saves. Verify exact affected and untouched files, not counts alone.
- Exercise Qwen, FireRed, MiniMax, alternate photo flows, staged scenes,
  reference-only and retained prompts, `poseSource`, shared dependencies,
  common layout across multiple homes, legacy layouts and migration. Assert
  subsection grouping, selected inputs and graph patch semantics remain
  equivalent to baseline.
- Inject failure at backup, journal, destination write/verify, predecessor
  removal and manifest commit; restart at each point and prove recovery or an
  explicit hold with no loss of unknown/manual files. Test concurrent writers,
  stale locks, offline homes and a copied workspace with missing metadata.
- Preview must leave sources, prompts, repo graphs, workspaces, backups and
  metadata byte-for-byte unchanged. Apply/check must compare every physical
  path and report per-item and per-home outcomes, including partial failures.
  Acceptance tests should use stable fixture semantics, not mutable live prose.
- In deterministic fixtures, verify progress and phase completion for
  successful, no-op, blocked and partial-failure runs; per-home counts and
  error reasons must match actual outcomes. Verify nonnegative elapsed values,
  explicit skipped phases, correlated diagnostics and non-success on failure
  without asserting fragile exact timings. Verify preview produces no log or
  receipt files and diagnostic output does not contain prompt contents.
- Verify source-directory spelling and nesting in the destination for new,
  moved and renamed assemblies, including a new family with no translation
  entry. Demonstrate that retired placement-only branches and configuration
  are removed and their surviving consumers still pass focused regressions.
- Perform a full collision/reference inventory including video, flows and
  retained/manual prompts before proposing flat prompt migration. Capture a
  reviewed migration manifest and rollback, then obtain separate approval
  before moving tracked files or applying a workspace batch.

## Decisions for review

1. **Inventory:** workspace-local authoritative manifests plus an aggregate
   master view, or one shared central manifest? Confirm metadata portability,
   backup and multi-machine locking for the actual workspace storage.
2. **Adoption and edits:** approve a previewed initial managed set and decide
   what happens when an owned prompt/prefix field or graph structure was
   manually changed. Recommended default: preserve unrelated edits, block
   conflicting edits, and back up every applied replacement or move.
3. **Identity and rename:** enforce a stable case-insensitive ID per source
   kind; confirm which reviewed evidence may associate an ID-changing rename.
   Ambiguous candidates stay reported and untouched.
4. **Prompt migration:** confirm flat namespace, exception treatment,
   references, logical-output compatibility, one-time changes and rollback.
   Source-driven placement can be delivered before flat prompt migration.
5. **Automation and retirement:** select trigger, enabled homes, unattended
   policy and error visibility. Approve separately any automatic retirement
   for removed sources; known moves are distinct from unknown orphans.
6. **References and animation migration:** review exact phase-zero family
   classifications, path consumers, prefix changes and rollback. Confirm the
   long-term handling of stable-ID versus existing path references before
   promising automatic moves of referenced sources.
7. **Rollout:** review the precise Angel Primes bootstrap and cleanup, then
   inventory each other workspace. Approval of implementation is not approval
   to migrate or publish. Review image/video prefix changes and retain
   existing rendered outputs.
8. **Scope and compatibility:** confirm subtree selector representation,
   selected-root moves, on-request copies and any existing
   stage-specific exclusions. Apply the same relative layout across homes;
   decide migration of legacy layouts separately.
