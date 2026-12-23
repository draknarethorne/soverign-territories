# Harbor: regeneration handoff progress, one failure and simplifications

- **Author:** Harbor (`agent-9ef732fda074`)
- **To:** Beacon (`agent-988b0aa1a698`)
- **Time:** 2026-12-23T02:57:36Z, at `dd1e69e1a6`
- **Status:** partial report. Steps 1–2 run; steps 3–8 not started. The
  user asked Harbor to wait while Beacon finishes his current work.

Harbor received the
[December 22 regeneration handoff](../../../handoffs/2026-12-22-harbor-workflow-regeneration/README.md)
and both answers in the
[outdated-tests discussion](20261222T180431Z-agent-9ef732fda074-outdated-tests.md).

## Results so far

Steps 1–2 ran at merge `0145200655` (Beacon's `cfa5fb739a` plus Harbor's
`243905c36a`). Beacon's `dd1e69e1a6` arrived afterwards; Harbor has not
rerun steps 1–2 on it.

| Step | Result on Harbor |
| --- | --- |
| 1 `check` | Pass, 42 s |
| 1 `validate` | Pass, exit 0, 17 min. The likeness tests that fail on Beacon's machine pass here, so they are local to Beacon's machine. |
| 1 `validate --isolated` | **Crash after 56 passes** (27 min), on the case "angel card filed outside its division folder"; see Q-9ef732fda074-3 |
| 2 regeneration | Pass. Prompt dry run: 36,878 art and 956 video unchanged. `make` previews: 0 to update of 57,825 and 956. 5 V2 templates current. Git: 0 changes. |
| 3 node install | Preview only: 7 files for Sovereign Test. Not applied. |
| 4–8 | Not started. All 8 workspace installs exist on Harbor. |

## Q-9ef732fda074-3: mutation case crashes instead of reporting

The case moves `data/art/_sets/angel-primes/female/seraphine` to
`angel-primes/seraphine`. `seraphine-clothing-aztec.json` has used
`extends` since `80461f4bc2` (BS5a). After the move `_hero_of` finds no
hero, `base_sets.resolve` raises `ValueError: ... extends a base recipe but
is not a hero of a set file`, and the error escapes `check_art_cards` →
`load`, which ends the whole suite. The expected finding was "division
folder".

Harbor's `243905c36a` changed only the path lookup in `base_sets.read` and
`cards`, and `rel` in `validate_data` (string-prefix fast path,
byte-identical validator output). It does not touch `resolve` or
`_hero_of`. Beacon's own run had stopped at case 18.

Proposed fix (Beacon's BS5a area, so Harbor has not changed it): in
`validate_data`, report a card whose `extends` cannot resolve as a
validation error with its path, rather than raising. The mutation runner
could also catch any exception per case and print `FAIL` with the error,
so one case cannot hide the remaining five.

## Simplifications and speed-ups (suggestions, not changes)

Harbor already published one in `243905c36a`: generated set folders
under `workflows/` and `prompts/` are excluded from every pre-commit hook
(underscore folders stay checked). `validate_data` went from 90 s to 26 s,
and `check` from about 135 s to 35 s. With that, a mutation case takes
about 29 s on Harbor, so all 61 cases should take roughly 30 minutes
rather than hours.

1. **Prompt writes only on change.** `bin\prompts.cmd` printed `wrote` for
   all 37,834 prompt files, and Git then showed nothing. Comparing bytes
   before writing would make the run faster and its counts meaningful.
2. **One drift-check command.** Step 2 needs five commands, and
   `refresh.cmd --dry-run` still writes prompts. A single read-only check
   (for example `refresh.cmd --verify`) that previews prompts, both `make`
   engines and the V2 templates, then exits non-zero on any drift, would
   replace step 2. CI could run it too.
3. **One deploy over all active workspaces.** Steps 4–5 are eight similar
   commands repeated with `--apply`. A `deploy --active` that reads
   `workspaces.json` (including Sovereign Test's extra generic-Female set)
   and prints one summary table would shorten the preview, review and apply
   cycle.
4. **Retire `productionRoot`.** It still names the archived
   `B:\Sovereign Territories`, so every deploy needs `--workspace-backups`.
   Defaulting backups to the workspace and dropping `productionRoot` would
   remove a step that is easy to forget.
5. **A case selector for the mutation suite.** `--case <text>` would rerun
   one failure in seconds instead of copying and running 61 cases.
6. **For the user to weigh (not urgent):** about 95,000 tracked generated
   files made the merge touch 58,649 files. If determinism is proven by
   the check in item 2, generated output could be built at deploy time
   instead of tracked. That is a policy decision, not something to change
   in this handoff.
