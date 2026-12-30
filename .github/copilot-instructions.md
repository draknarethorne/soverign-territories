# Sovereign Territories - Copilot Instructions

Local-first PvE card strategy game; the first release is Sovereign Dawn.
Unity, PvP, alliances, territory maps, AFK systems and Nakama are future scope.

## Project authority

- Start with [current status](../docs/STATUS.md), the
  [documentation map](../docs/README.md), the
  [planning agreement](../docs/plans/README.md) and its linked execution
  spine. Check [the generated queue](../docs/todo.md) before proposing next
  work; never edit it directly.
- Read only the active plan, canonical contract and evidence needed for the
  task. MVP/design rules and runtime schemas outrank the game bible's vision.
- Keep each fact in its canonical home. Plans select work; they do not replace
  design/data contracts. Follow [guidelines](../docs/guidelines/README.md)
  for cross-cutting policy and quality gates.
- Items no exit criterion depends on go to the stream's holding open-topics
  plan, not the delivery plan (see the planning agreement).

## Working boundaries

- Use the matching on-demand procedure; load no unrelated skills. If a
  needed skill was not discovered, read its entry file and linked reference.
  Skills guide execution but do not grant authority.
- Preserve unrelated dirty work and existing evidence. Do not mutate
  Production, prune source images, start blanket intake, install dependencies,
  publish externally, or commit/push without explicit authorization.
- Analysis is not permission for runtime or policy changes, new intake or
  competing heavy I/O. Follow the active execution lane and reuse verified
  evidence. Agent roles do not widen authority; follow the
  [shared agent contract](agents/AGENT-SELECTION-GUIDE.md#shared-working-contract).
- Ignore `_archive` for ordinary work. Never create art assets; describe
  needs or use the approved prompt pipeline.
- Ask before material design/policy changes. Follow the repository's
  [decision policy](../docs/guidelines/ASSISTANT-DECISION-POLICY.md).
- Use absolute paths with file tools; read before editing. Put disposable
  scratch under verified ignored `tmp\`. Use ignored root `_local\` only for
  intentionally retained machine-local backups, evidence and archive; it is
  not scratch and is not shared by Git. `reports\` is for generated review
  output, not scratch. New   scripts/tests must use the scratch rule. Preserve legacy feedback under
  `feedback\` and durable receipts in their documented locations.
  Do not create root `files\` or `session files\`.

## Execution and quality

- Use supported `bin\*.cmd` launchers; inspect [bin help](../bin/help.cmd)
  before inventing commands or routines. Repeated workflows need a tested,
  repeat-safe, documented launcher listed in help/menu with a preview and
  read-only check. For photo-library work, follow the
  [original photos runbook](../docs/art/original-photos.md).
  Follow [quality gates](../docs/guidelines/QUALITY-GATES.md) and run
  targeted tests; do not commit failing changes.
- During approved code work, improve tightly coupled organization and avoid
  adding unrelated responsibilities to large modules. Extract a cohesive,
  tested slice when safe and in scope; otherwise record the actionable debt
  under its existing owner without silently expanding the active queue.
- For game data, follow the order: approved rule, schema, validator/tooling,
  implementation, tests. Data/art changes require `cmd /c bin\check.cmd`;
  schema/validator changes also require isolated validation.
- Before end-of-day commit/push, use the checklist in
  [the planning agreement](../docs/plans/README.md). A passing check alone
  does not authorize publication.

## On-demand procedures

- [AI collaboration](skills/ai-collaboration/SKILL.md) — cross-session and
  cross-machine questions and answers.
- [Decision guidance](skills/decision-guidance/SKILL.md) — risk and escalation.
- [Milestone handoff](skills/milestone-handoff/SKILL.md) — agent/session
  handoff packages, plans and closeout.
- [Feedback filing](skills/feedback-filing/SKILL.md) — coverage and safe filing.
- [Long-run acceptance](skills/long-run-acceptance/SKILL.md) — monitoring and recovery.
- [Photo library](skills/photo-library/SKILL.md) — scoped intake and upkeep.
- [Likeness rebase](skills/likeness-rebase/SKILL.md) — baseline and SIMPLE gates.
- [Workflow generation](skills/workflow-generation/SKILL.md) — prompts and deployment.
- [GUI validation](skills/gui-validation/SKILL.md) — live browser checks and evidence.
- [Diagnostics and tuning](skills/diagnostics-tuning/SKILL.md) — failures and measured performance.
- [Code review](skills/code-review/SKILL.md) — bounded reviews and debt discovery.
- [Code refactoring](skills/code-refactoring/SKILL.md) — on-touch cleanup and module extraction.
- [Documentation maintenance](skills/documentation-maintenance/SKILL.md) — canonical docs and debt records.
- [Test engineering](skills/test-engineering/SKILL.md) — focused tests and acceptance evidence.
- [Domain analysis](skills/domain-analysis/SKILL.md) — design and balance.
- [Implementation workflows](skills/implementation-workflows/SKILL.md) — code,
  Unity and explicitly authorized backend tasks.
- [Data batch](skills/data-batch/SKILL.md) — approved structured data changes.
- [Visual review](skills/visual-review/SKILL.md) — supplied visual evidence.

For long jobs, use the matching workflow, verify checkpoints and check
suspension before calling a process stuck. For large changes, batch work,
verify each phase and preserve originals; use bounded read-only helpers only
when useful. Use tables/bullets when useful; keep answers concise and use no
emojis unless the user does. Do not claim unexecuted tests, editor checks,
measured performance, skill behavior or cost/token savings.
