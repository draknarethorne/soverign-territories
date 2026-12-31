# Sovereign Territories Documentation

**MVP tagline:** *Build the Deck. Conquer the Campaign. Level Your Heroes.*
**Future vision:** *Build the Deck. Rule the Map. Automate the Empire.*

## Current status

Design and art are ahead of gameplay data; there is no Unity project yet. Starter decks,
packs, and manifests are out of sync with the current card set. [STATUS.md](STATUS.md) is
the state/decision summary: current state, decisions made and open questions,
data debt, and the readiness gates.

For ongoing library work, start with the
[pinned resume recap](recap/README.md), then
[execution spine](plans/2026-11-05-priority-reset.md#execution-spine) and the
[focused queue](todo.md). The design reading order below is not today's
operational task order.

For cross-cutting working agreements, use the
[guidelines index](guidelines/README.md). For historical material, use the
[archive guide](guidelines/ARCHIVE-GUIDE.md): it
separates project/design records, art reports, superseded plans, recaps and
incorporated feedback. Archives are history, not another active queue.

For questions between sessions or machines, use the
[collaboration guide](collab/README.md). For a continuation and its required
artifacts, use the [handoff guide](handoffs/README.md). Neither authorizes
actions or automatically transfers private files.

The [Nov 5 Copilot collaboration review](audits/2026-11-05-copilot-efficiency/README.md)
records measured session/tool/context overhead, billing limitations and
skills/launcher/handoff proposals. Its linked adoption record distinguishes
the user-authorized repository skills/quality slice from deferred proposals;
it is not another working agreement or permission to change models.

## Read in this order

1. [Game Bible](game-bible.md) — player promise, principles, and phased vision.
2. [Feasible Solo-Developer MVP](mvp/solo-dev-realistic-mvp.md) — authoritative MVP
   scope and schedule.
3. [MVP Dependency Plan](mvp/mvp-scope-final.md) — build order and acceptance checks.
4. [Combat Calculation Specification](design/combat-calculation-spec.md) — deterministic
   battle rules.
5. [Deck and Formation Rules](design/deck-progression-rules.md) — legality, one-hero
   formation, copy limit, and rarity budget.
6. [MVP Tutorial Flow](mvp/tutorial-flow.md) — short onboarding sequence.
7. [Project Status](STATUS.md) — what is true now, what is decided, what is next.

## Canonical source matrix

| Concern | Primary source | Rule |
| --- | --- | --- |
| Vision and long-term phases | `game-bible.md` | Vision does not override executable MVP details. |
| MVP scope and schedule | `mvp/solo-dev-realistic-mvp.md` | Wins on MVP scope/scheduling conflicts. |
| MVP delivery order | `mvp/mvp-scope-final.md` | Defines dependencies and acceptance checks. |
| Combat rules | `design/combat-calculation-spec.md` | Owns exact combat behavior. |
| Formation/deck rules | `design/deck-progression-rules.md` | Owns copy, hero, rarity, and budget behavior. |
| Tutorial | `mvp/tutorial-flow.md` | Owns required onboarding sequence. |
| Runtime data contracts | `../data/schemas/*.json` | Schemas, validators, and runtime tooling are authoritative. |
| Art-direction pipeline | `../data/art/README.md` | Authoritative for how card art is produced (identity files, components, templates, `gen_prompt.py`). |
| Source-driven workflow generation | [Selected design](design/art-workflow-generation.md) and [sample representation](design/art-workflow-generation-examples.md) | WFP1 design reviewed December 6: source-driven placement, canonical names and separately reviewed flat-prompt migration. Not the current runtime contract or implementation/migration approval. |
| Shared art base sets | [Selected design](design/art-base-sets.md), [authoring reference](design/art-base-sets-authoring.md) and [art data reference](../data/art/README.md) | The design and authoring reference own base selection, merge and authoring rules; runtime implementation and current data live in `data/art/` and `tools/generators/`. BS5a owns the active migration sequence (Phase 1); the [Phase 1a plan](plans/2026-12-22-art-base-sets-phase-1a.md) holds the rest of the model. |
| ComfyUI workflow runner | [Design skeleton](design/comfyui-workflow-runner.md) and [ST ComfyUI tools plan](plans/2026-12-30-st-comfyui-tools.md) (SC12, was EX1) | Vision and open decisions for running deployed workflows on library images; largely realized as the CLI plus the ST ComfyUI panels. The retired [execution plan](plans/_archive/superseded-prompts/2026-12-07-comfyui-execution.md) keeps the lessons. |
| ST ComfyUI panels | [As-built design](design/st-comfyui-panels.md) | ST Queue (ST Batch merged in), ST Jobs, ST Live and ST Upgrade tabs, queue-time composition, the engine registry and output naming. |
| ST filename prefix | [Approved design](design/st-filename-prefix.md) and [prefix-field analysis](analysis/st-comfyui/README.md) | The field-free prefix node: required and advanced inputs, the group rule, the default layout, the variant rule, the queue-time path stamp and the shared conversion rule (SC13). |
| Workflow template versions | [Proposed design](design/workflow-template-versions.md) | At most two active template versions (a default baseline and a candidate under test), how a candidate is tried, promoted and archived, and the version choice in generation and the ST tabs (SC17). |
| ST chain | [Proposed design](design/st-chain.md) | Staged workflow chains, keepers, pick modes, scene roles and the ST Chain sidebar vision. |
| Art prompts and engines | [Direction](design/art-prompt-engines.md) and [engine trials](analysis/art-engines/README.md) | Engine roles, prompt trimming for Qwen21, pose-owned feet cues, hide-but-keep workflows; measured stage results and timings. |
| Art prompt slots | [Proposed design](design/art-prompt-slots.md) and [slot analysis](analysis/art-slots/README.md) | One slot vocabulary (token, label, choice list) shared by the generator, `data/art`, templates and ST nodes; default coupling, template skeleton and client choices (PV7 to PV9). |
| How to create art and video | `art/tutorial-art.md`, `art/tutorial-video.md` | Step-by-step for writing and tuning the art and animation JSON, by hand or with an AI assistant. |
| Original photos | `art/original-photos.md` | Flow chooser, runtime requirements, retained originals/variants, maintained full/head/chest outputs and recovery. Prepared sandbox integration exists; direct legacy originals/incremental production cutover remains gated. |
| Likeness processing design | [Future state](design/likeness-processing-future-state.md), [current state](design/likeness-processing.md), [legacy rules reference](design/likeness-legacy-rules.md) | Future state is the target that guides incremental simplification; current state describes today's flow and its areas of concern. The [processing contract](art/likeness-processing-contract.md#latest-precedence-and-ownership) owns selected rules. Cast rules are in the current state's [cast identities](design/likeness-processing.md#cast-identities) section. |
| Likeness run evidence | [Likeness runs](analysis/likeness-runs/README.md) | One document per run or comparison: inputs, code, receipts, timings and observations. Evidence for the current state, not rules or plans. |
| Library/art execution order | [Reset spine](plans/2026-11-05-priority-reset.md#execution-spine) and [planning agreement](plans/README.md#the-pattern) | One active milestone queue; domain contracts/deferred tasks stay holding. Proposals and historical schedules do not authorize mutation or Production. |
| Assistant decision boundaries | [Decision policy](guidelines/ASSISTANT-DECISION-POLICY.md) and [structured matrix](guidelines/config/assistant-decision-policy.yaml) | Repository-scoped tiered authority for autonomous work; subordinate to the active plan, project instructions, user approvals and canonical domain contracts. |
| Prime flows | `art/prime-flows.md` | Existing normal-photo Prime tests, Qwen/FireRed differences, input storage and the retired FireRed face lock. Frame variants are retired. The manual migration is complete; remaining workflow work is in the [art base sets plan](plans/2026-12-22-art-base-sets-phase-1a.md). |
| Likeness target contract | [art/likeness-processing-contract.md](art/likeness-processing-contract.md) | One engine; distinct grouping/matching/classification/authorization; protection; source/reset boundaries; approved decisions and unresolved calibration/naming questions. |
| Earlier likeness reassessment | [Main Q&A/evidence](plans/_archive/superseded-library/2026-11-09-likeness-process-reassessment.md) and [numbered phase map](plans/_archive/superseded-library/likeness_process/README.md) | Archived Dec 16; history only. Open items were dropped or moved to the likeness delivery plan, spine and open topics. |
| Curation/recovery foundations | [art/likeness-curation-contract.md](art/likeness-curation-contract.md) | Stable metadata, core versus retention, Review/Reject/retirement and transaction safety, with explicit precedence over old delivery sketches. |
| Installed sandbox evidence | [art/likeness-sandbox-trial.md](art/likeness-sandbox-trial.md) | Saved run/config/cache provenance, physical outcomes, diagnostics, residual moves and acceptance limits; not a second policy source. |
| Prompt migration rationale | [art/prompt-migration-context.md](art/prompt-migration-context.md) | Pipeline boundaries, scoped render observations, label/token distinctions and unaccepted historical proposals. The [art base sets plan](plans/2026-12-22-art-base-sets-phase-1a.md) owns new work. |
| Prompt structure | [art/prompt-structure.md](art/prompt-structure.md) | Source-ordered, phase-aware prompt composition, vocabulary reuse, deliberate anchors and migration verification. |
| Face likeness and galleries | [art/likeness.md](art/likeness.md) | Current general/Artist entry points, identity inspection, matching evidence, gallery navigation, staged actions and supported recovery. Dated reorganisation reports are historical evidence, not command or policy sources. |
| ComfyUI workflows and launchers | `../workflows/README.md` | Workspaces (one home per set, `_templates`, `_custom` and `_static` layout, legacy `zz_` migration guard), the Qwen, FireRed and MiniMax engines, hand-curated workflows, the common commands and `../bin/*.cmd`. |
| Gallery-driven reference rendering | [Workflow runbook](../workflows/README.md#offline-reference-rendering-foundation) | Exact-source batch export, isolated Sovereign Females pilot execution, durable scoped receipts and explicit synthetic retention; not permanent stage/template migration. |
| Hero/dragon vision roster | `codex/heroes/sovereign_dawn_codex.md` | The 10-element / 30-hero long-horizon roster + the Sundering storyline (`SD-001` to `SD-030`). **Ideation-tier vision**, not MVP scope — a subset ships first. A roster, not the codex: the JSON wins, and `bin\audit.cmd codex` checks the pages against it. |
| Angel Primes roster and builds | `codex/heroes/angel_primes_codex.md`, `angel_primes_physique.md` | The 22 angels (a proposed exclusive `AP-001` to `AP-022` series): element, alignment, colours, and why each is built as they are. The art identities win. |
| Current state and decisions | `STATUS.md` | Summarizes verified state and decisions; execution order/closeout lives in the spine, rules in the rows above, dated observations in recaps. |
| Your queue | `todo.md` | Generated by `bin\todo.cmd` from the active spine's explicit Queue focus; later spine/domain tasks remain linked backlog. Never edit generated tasks by hand. |
| Planning agreement and domain inventory | `plans/README.md`, `plans/YYYY-MM-DD-<slug>.md`, `plans/_archive/`, [`plans/ideas/`](plans/ideas/README.md) | Spine owns selected executable IDs and milestone closeouts. Domain plans preserve contracts, source/evidence and deferred tasks with resume gates. Transfer explicitly; archive only fully disposed scopes, not 90%-complete guesses. Ideas no milestone exit needs live in `plans/ideas/`, outside the generated queue. |
| The day, reflected | `recap/README.md`, `recap/YYYY-MM-DD-HHMM-recap.md` | One reflection per working day: what was done, what was good, what was bad, what to improve, the top actions for you. |
| Render QA | `art/output-qa-checklist.md` | Human check of rendered images (identity, anatomy, text, wardrobe). |
| Art packs, dynamic ComfyUI prompts | `art/art-packs-and-comfy-node-proposal.md` | Proposal: zip packs of art JSON and custom nodes on one shared prompt library. |

## Art reading map

Use current runbooks for commands, not a dated experiment or a proposal:

| Purpose | Read |
| --- | --- |
| Source photos, preparation, backups, selected inputs | [Original-photo runbook](art/original-photos.md#choose-the-right-flow) |
| Inspection, prepared clean-start, galleries and staged actions | [Likeness guide](art/likeness.md) |
| Create art/video JSON and run generation | [Art tutorial](art/tutorial-art.md), [video tutorial](art/tutorial-video.md), [workflow source of truth](../workflows/README.md) |
| Organize and review prompt sections | [Prompt structure](art/prompt-structure.md) |
| Select images, export rendering batches and review results | [Reference-rendering runbook](../workflows/README.md#offline-reference-rendering-foundation) |
| Rules and acceptance limits | [Processing contract](art/likeness-processing-contract.md), [curation foundations](art/likeness-curation-contract.md), [ordered active work](plans/README.md#current-library-work-order-oct-23) |
| Dated observations/rationale, not current commands | [Sandbox trial](art/likeness-sandbox-trial.md), [library context](art/library-reconciliation-context.md), [prompt migration context](art/prompt-migration-context.md), [pipeline design history](art/comfyui-art-pipeline.md), [template analysis](art/template-analysis-findings.md) |
| Unimplemented product/automation proposals | [Automation](art/comfyui-automation-proposal.md), [art packs/custom nodes](art/art-packs-and-comfy-node-proposal.md), [Thorne Studio](art/thorne-art-studio-proposal.md) |

The [Oct 25 full-read/disposition ledger](plans/2026-10-12-tooling-debt.md#oct-25-full-art-document-reconciliation)
accounts for every starting art document, including retained independent
references and the two superseded reorganisation reports. No active guide
requires an archive to recover a current rule.

## Phases

| Phase | Approved focus |
| --- | --- |
| MVP | Local-first cards, a meaningful starter deck from **Darkness and Light** (decided Oct 9, 2026; a subset of the vision roster, Fire, Grass, Water and Earth are the next cycle), deterministic 8×8 PvE, short linear campaign, save/reward loop. |
| 1.1 | Only evidence-backed expansion of campaign/content or one progression/async experiment at a time. |
| 2+ | Exploration, economies, deeper progression, or more elements/heroes from the vision roster after separate design and data validation. |
| 3+ | PvP, alliances, territory conquest, trade, and live-service operations after fairness and operational gates. |

> **Vision vs. MVP:** `codex/heroes/sovereign_dawn_codex.md` describes the full 10-element / 30-hero arc (the 10 Drakn
> sisters, their 10 bound heroes, their 10 Elder Dragons, introduced across generations Pokémon-style). The art
> phase proved we can *produce* art for all of it; the MVP ships a **subset of elements**, not the whole roster.
> The two are a staged timeline, not a contradiction. The MVP element set is decided (Darkness and Light, Oct 9, 2026;
> see [plans/2026-10-09-finals-and-mvp.md](plans/_archive/superseded-prompts/2026-10-09-finals-and-mvp.md) D4 and the decisions in [STATUS.md](STATUS.md)).

## Data and tooling

- Runtime game data: `../data/`
- Machine-readable schemas: `../data/schemas/` (narrative notes for them in `specs/`)
- Cards: `../data/cards/`
- Products/rewards: `../data/products/`
- Art-direction source + pipeline: `../data/art/` (see `../data/art/README.md`); generated prompts in `../prompts/`
- Animation (video) source: `../data/animation/` (see `art/tutorial-video.md`); generated ComfyUI workflows in `../workflows/`
- Validation, generation and workflow utilities: `../tools/` (validators, generators, `workflows/comfy_workflows.py`); quick launchers in `../bin/`
- Design prototypes (not tooling; scratch output only): [`../prototypes/`](../prototypes/README.md), such as the [art workflow-source prototype](../prototypes/art-workflow-sources/README.md)

When a game rule changes, follow: design rule → schema → validator/tooling → implementation
→ tests → high-level reference. Do not implement numeric behavior from the game bible.

## Governance and audit trail

- [Quality gates](guidelines/QUALITY-GATES.md)
- [Change management](guidelines/CHANGE-MANAGEMENT.md)
- [Release checklist](guidelines/RELEASE-CHECKLIST.md)
- [Documentation audit, Oct 12, 2026](audits/2026-10-12-docs-audit.md) (conflicts, stale statements, what was fixed)
- [Art-document reconciliation, Oct 25, 2026](plans/2026-10-12-tooling-debt.md#oct-25-full-art-document-reconciliation) (full-read coverage, current authority and dispositions)
- [Archive index](_archive/README.md)

## The `_archive` convention

Every archive folder in the repo is named `_archive` (`docs/_archive`, `data/_archive`, `prompts/_archive`, ...).
It preserves history, not disposable trash; archival alone authorizes no purge.
For documentation and raw feedback, both physical folders and their indexes
follow the [archive filing model](guidelines/ARCHIVE-GUIDE.md#physical-layout-and-ongoing-filing).
Rules:

- Nothing under an `_archive` folder is current, and it is **not** read as documentation or data unless explicitly
  requested (assistants, searches, link checks, and validators skip it).
- Move tracked superseded material with `git mv`, preserving historical prose
  and raw source text. Update link destinations when moving; navigation indexes
  may link to history explicitly as history, never as current authority.
- File each new document in the appropriate topic/status/month folder **and**
  update its archive index and live owner/transfer ledger in the same change.
  Do not leave a flat pile for a future cleanup. Verify references, generated
  consumers and preservation before claiming the filing complete.
- Active folders that start with an underscore (`data/art/_templates`, `_sets`, `_schema`) are **not** archives.

## Readiness rule

Do not use "MVP ready" until the readiness gates in [STATUS.md](STATUS.md) are checked.
