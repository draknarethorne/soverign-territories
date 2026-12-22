# Agent handoffs

Use **handoff** for the noun and **hand off** for the verb. A handoff is a
specific continuation for another session, agent or machine. It is not a
new plan, a grant of authority or proof that the recipient has received it.
The [planning agreement](../plans/README.md), current user instructions and
canonical task owners remain authoritative.

## Layout

Create one uniquely named folder per handoff, for example
`docs/handoffs/2026-11-21-example/`:

```text
docs/handoffs/<handoff-id>/
  README.md             reviewed, shareable continuation and artifact ledger
  payload/              private required files; Git ignores this directory
```

Name folders for the topic and time, adding a unique suffix on collision;
never overwrite an existing handoff. The handoff README can be tracked only
after review for sensitive content. Keep payload files under `payload/`,
not next to the tracked README. The repository ignore rule protects that
specific directory at this depth; verify it with `git check-ignore` before
copying anything and use `git ls-files` to ensure nothing under the payload
is already tracked. Never force-add a private payload. An ignore rule is not
encryption, access control, a backup or a transfer mechanism.

Do not use a session folder or disposable `tmp/` as the sole copy of a
required handoff artifact. Copy only the exact required files from verified
sources; do not move originals, copy whole libraries or treat recovery
receipts as disposable. Use a user-approved private channel or durable shared
location when another machine needs the payload. This repository does not
provide one automatically: an ignored local folder is still local and Git
does not carry its contents. Without an approved available channel, mark
transfer pending and stop only work that depends on those files.

## Write the continuation

Use the [milestone-handoff procedure](../../.github/skills/milestone-handoff/SKILL.md)
to verify current authority, actual process/worktree state and the active
plan. Keep the handoff compact and link to canonical contracts and evidence
instead of duplicating plans. A communication-only handoff does not change
task ownership or Queue focus. Record:

- Sender, intended recipient, creation time, branch/revision and status;
  distinguish a local draft, published document and recipient acknowledgment.
- Current work, exact starting state and next entry gate; identify what is
  observed, historical, pending or unknown. Do not prescribe cleanup/reset
  when the recipient already has the desired baseline.
- Allowed and prohibited roots/actions, user-only decisions, live run IDs,
  processes, receipts, failed stages and recovery boundaries. State when
  no writer was observed, with its observation time, rather than assuming it.
- Test/validation evidence, open exceptions and canonical task owners. A
  successful run does not imply human identity, crop or Production approval.
- Each required artifact's safe alias, purpose, exact byte length and SHA-256,
  source/baseline binding, intended recipient and expected relative payload
  path. Mark optional or historical artifacts separately from prerequisites.
  Avoid publishing sensitive paths, filenames, photo inventories or private
  data; if metadata is sensitive, keep its detailed ledger private too and
  publish only a safe pointer/status.
- Whether each artifact was locally verified, transferred and independently
  received/verified. Record the approved channel or a safe reference to it
  without exposing credentials. A hash or Git commit is not delivery.

Keep related questions and answers together under the
[collaboration protocol](../collab/README.md), linking the handoff rather
than creating a competing conversation. Never assume the other agent has
read a pushed revision.

## Copy and verify

1. Determine exactly which files the recipient needs for the actual starting
   state. Check the original bytes and SHA-256 against the reviewed authority;
   a stale or mismatched source is a blocker, not a plan to reconstruct.
2. Resolve the specific source and intended `payload/` paths. Refuse linked
   paths, traversal, unexpected existing destinations and unsafe sources.
   Use non-overwriting copies; preserve originals and all competing copies.
   Verify each copied file's size and SHA-256 against the reviewed value.
3. Transfer the verified bytes by the agreed private channel. The receiver
   independently checks the exact file, size and SHA-256 at its intended
   destination before use, reports received/missing/mismatch, and checks
   that its actual baseline and permissions match the handoff. A prior
   verified copy does not establish that a new destination exists.
4. On mismatch, missing file, unavailable channel or changed baseline,
   preserve evidence, report the discrepancy and stop dependent work.
   Do not substitute similarly named files, reformat JSON, overwrite a
   competing version or silently re-run cleanup.

## Handoff index

| Handoff | State |
| --- | --- |
| [Art and prototype continuation](2026-12-22-art-workflow-vnext/README.md) | Local draft for the next Beacon chat: finish the current BS1e → BS1d → BS5a order, coordinate Harbor's independent generation/deploy check, then start AT20 on a separate branch. Not published or acknowledged. |
| [Beacon: art continuation](2026-12-20-beacon-art-continuation/README.md) | Superseded as the current resume point on December 22; retained as historical context. The new handoff owns the current order and prototype gate. |
| [Harbor: regenerate workflows and align workspaces](2026-12-22-harbor-workflow-regeneration/README.md) | Current Harbor execution handoff and the branch's final acceptance: deterministic regeneration, V2 node, preview/apply every active workspace with workspace-local backups, tmp/`_local` inventory. Recipient acknowledgment pending. |
| [Harbor: workspace sync and cleanup](2026-12-20-harbor-workspace-sync/README.md) | Superseded for execution by the December 22 regeneration handoff; retained as history. |
| [Base-set deployment baseline](2026-12-15-base-set-baseline/README.md) | Superseded as the resume point by the December 20 Beacon continuation; keeps the BS5a history. |
| [Base sets: independent review (BS1e)](2026-12-11-base-sets-review/README.md) | Beacon to the user-chosen independent reviewer (Harbor or a fresh Beacon): read-only review of the trait-driven design and standardisation prototype v2, answered in the review brief. Not yet acknowledged. |
| [Base sets: start BS0 and BS1a](2026-12-10-base-sets/README.md) | Beacon same-machine continuation after the source-driven closeout; the validation pass and BS1a walkthrough were done December 10-11, and the work moved to the BS1e design review. Superseded by the base sets review handoff. |
| [Likeness L1: trusted rebase correct](2026-12-08-likeness-l1-trusted-rebase/README.md) | Harbor same-machine continuation after the Dec 8 step-back. Completed Dec 21: the fresh trusted rebase (L1-L3) was approved; see the [completed delivery plan](../plans/_archive/completed/2026-12-02-likeness-delivery.md#dec-21-closeout). Daily intake is held for a later branch. |
| [Source-driven pipeline: start WFP1](2026-12-06-source-driven-pipeline-start/README.md) | Beacon same-machine continuation for WFP1 decisions and WFP2 inventory; completed (the plan closed December 10). Superseded by the base sets handoff. |
| [Likeness current-state analysis](2026-12-05-likeness-current-state-analysis/README.md) | Completed on Harbor Dec 6-8: trusted protection, C1-C3, C5, C17, rival-review placement and layout A. Superseded by the L1 handoff. Run evidence is in [likeness runs](../analysis/likeness-runs/README.md). |
| [Pull, reconcile and push](2026-12-04-pull-reconcile-push/README.md) | Local Harbor continuation; merge of Beacon's 16 commits pending, push needs user confirmation. |
| [Beacon art and workflow continuation](2026-11-23-beacon-workflow-continuation/README.md) | Same-machine successor acknowledged; source-first workflow work is waiting for the user's curated files. |
| [Library, studio and Gallery planning](2026-11-23-library-studio-planning/README.md) | Harbor acknowledged the handoff; shared interface and other decisions remain open. |
| [Cleaned SIMPLE rehearsal](2026-11-21-cleaned-simple-rehearsal/README.md) | Historical cleanup-plan evidence; both rehearsals completed, no new replay authorized. |

Keep an active or transfer-pending handoff in place. Archiving or deletion
requires explicit disposition of every needed payload, recipient and
canonical owner; an archive is not permission to discard private evidence.
