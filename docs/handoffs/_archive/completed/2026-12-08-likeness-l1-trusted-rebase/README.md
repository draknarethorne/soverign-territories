# Likeness L1: trusted rebase correct

| Field | Value |
| --- | --- |
| Sender | Harbor session that resumed the Dec 5 current-state handoff (Dec 6-8) |
| Recipient | A new chat session on this same machine (Harbor) |
| Created | 2026-12-08 afternoon, local time |
| Branch / revision | `work/sandbox-rebase-acceptance`; published in the commit that adds this folder (parent `349be3672`) |
| Status | Published; not yet acknowledged |

## Why this handoff exists

The previous chat ran from protection through re-scoring removal, the
944x1104 layout and cast design. Goals grew mid-stream, which the user has
seen cause patchwork before. On Dec 8 the user and assistant stepped back,
consolidated the plans and agreed on one ordered path. This chat starts
the first milestone with a clean context. Everything it needs is in the
documents linked below; the old chat holds nothing that is not recorded.

## Read first

Read only these. Older documents contain retired ideas; the milestones plan
lists them under
[current sources and retired concepts](../../../../plans/_archive/completed/2026-12-02-likeness-delivery.md#current-sources-and-retired-concepts).
Do not use anything else as instructions; on any conflict these win.

1. [Likeness milestones](../../../../plans/_archive/completed/2026-12-02-likeness-delivery.md): L1-L5,
   how we work, current sources, retired concepts, the concern and task
   map, the parking list and the step-back log.
2. [Current state](../../../../design/likeness-processing.md), especially
   [areas of concern](../../../../design/likeness-processing.md#areas-of-concern)
   C6 and C7, and the trusted auto-protection section.
3. The [processing contract](../../../../art/likeness-processing-contract.md#latest-precedence-and-ownership)'s
   Dec 8 reading guide and its bullets from Dec 1 onward, for the selected
   trusted-folder rules.
4. The verbatim sections at the end of the
   [spine](../../../../plans/2026-11-05-priority-reset.md) from "Dec 6 Harbor
   trusted-protection refinement" onward, for the user's own words.
5. [Future state](../../../../design/likeness-processing-future-state.md) and
   [cast markers and rebuild](../../../../plans/_archive/superseded-library/likeness-cast-and-rebuild.md)
   for direction only; cast is L3, not L1.

## Work: L1 trusted rebase correct

Queue focus: IU16, IU19, IU12, IU14 (plus RA2o for documents).

| Item | What is known | What is needed |
| --- | --- | --- |
| C6 durable protection (IU16) | Trusted-folder protection works within a run (slice 1, Dec 6-7), but the applied catalogue records 0 protected people and photos, so a later intake or rebase cannot see it | The user's decision on what is saved and how it interacts with trusted growth. Ask one question at a time before coding |
| C7 remainder (IU19) | Trusted photos have one first-pass score of record. The first pass scores against `initial_cores`, while placement, the red check and recovery use the separately built `cores`. With settlement disabled, any trusted hold or rival still blocks publication | Trace whether one reference set can serve both; decide the blocking rule with the user |
| Under-sized trusted folder (IU19) | In `mw-20261208-01`, Katia Duvanti (3 photos) formed no identity: one photo went to Lora Cross's **Gallery**, one to Freya Hadley's Review, one to `Various\review` | Decide with the user whether a trusted photo may enter another identity's Gallery; record the rule, then implement |
| Empty folders (IU12) | The same run left 11 empty `Various\<Name>` folders after placement | Remove or explain them as part of placement |
| Rival placement (IU14) | Rival-review placement was installed-verified Dec 8 (`b22c76ed9`) | Confirm on the L1 exit run; the nonmoving audit belongs to the later untrusted-photo plan |

**Entry step:** write the baseline run report for `mw-20261208-01` from its
existing receipts (no rerun) under
[likeness runs](../../../../analysis/likeness-runs/README.md). Then take the
items above in order, one question or slice at a time.

**Exit:** a fresh Universe from
`B:\Sovereign Territories Intake\Most Wanted 2026-12-08`, previewed,
applied and checked, shows protection saved in the catalogue, no
unexplained trusted photo in another identity's Gallery, and no empty
leftovers. Write its run report, then do the step-back review and update
the step-back log in the milestones plan before L2.

## Authority

- Allowed: code and documentation for L1 slices with focused tests;
  creating and running disposable Universes under
  `B:\Sovereign Territories Universes` **when the user asks**.
- Not allowed: Production (`B:\Sovereign Territories`) writes, source
  pruning, Universe resets or reruns the user has not asked for, and
  weakening the publication block or the rejection, cast, core and
  photo-protection safeguards.
- Ask before committing or pushing. Before any commit, run
  `cmd /c bin\check.cmd` with `.venv-processing\Scripts` first on `PATH`.
- New ideas go to the milestones plan's parking list; do not widen L1.

## Evidence

Universe `mw-20261208-01`, kept for comparison; its library root is
`B:\Sovereign Territories Universes\mw-20261208-01\Sovereign Territories Sandbox\Working`.

- Source `B:\Sovereign Territories Intake\Most Wanted 2026-12-08`, 243
  verified photos; Universe manifest SHA-256
  `7af2e13e2625e851cf9616d67f31c417f09149182e178b21e85f3fbd6b847ccb`.
- Preview 490 s, apply 381 s, with default workers; `normal-rebase --check`
  and `people-gallery --check` passed (3,335 files).
- Receipts: `_reports\runs\normal-rebase-mw-20261208-01-preview.json` and
  `normal-rebase-mw-20261208-01.json`; console logs in
  `_reports\runs\console\`.
- Result: 9 Models, 1 Prospect (Freya Hadley), 16 in `Various\review`;
  layout A verified (Gallery full/chest/head, Review full only).

Also kept: `mw-angels-rivalreview-20261207-01` (current logic) and
`mw-angels-20261205-01` and `mw-clean-20261207-01` (old logic). Other
Universes were deleted on Dec 8 at the user's request.

## Processes

At handoff, no likeness process was running. Two stale `http.server`
processes (PIDs 9948 and 32152, port 18791) serve a deleted Universe; they
are harmless and can be stopped by PID.

## Resume commands

See [launcher help](../../../../../bin/help.cmd). A fresh Universe and rebase:

```text
bin\universe-sandbox.cmd --name ID --mode empty --source-various "B:\Sovereign Territories Intake\Most Wanted 2026-12-08" --disposable-no-backup --apply
bin\normal-rebase.cmd --root <Working> --cache <Working>\_likeness\general\cache.json --profile lean --run-id ID --fresh-source-release --trusted-named-intake --reconsider-holds --disposable-no-backup --dry-run
bin\normal-rebase.cmd --root <Working> --cache <Working>\_likeness\general\cache.json --profile lean --run-id ID --fresh-source-release --trusted-named-intake --reconsider-holds --disposable-no-backup --apply --sandbox-apply-draft
bin\normal-rebase.cmd --root <Working> --profile lean --run-id ID --check
bin\people-gallery.cmd --root <Working> --cache <Working>\_likeness\general\cache.json --check
```

Apply needs the explicit `--cache`; without it the cache resolves outside
Working and apply stops safely. Check the exact options against
`bin\help.cmd` and the latest run report before running; the default of 4
preparation workers needs about 11 GiB free memory (use
`--preparation-workers 2` on both preview and apply when less is free). No
reset or intake is needed to start L1's entry step.
