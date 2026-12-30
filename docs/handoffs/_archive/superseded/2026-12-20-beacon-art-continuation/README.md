# Beacon: art base-set continuation (December 20)

| Field | Value |
| --- | --- |
| Sender | Beacon (workflow stream), this machine |
| Recipient | A new Beacon chat on this machine |
| Created | 2026-12-20 |
| Branch | `work/sandbox-rebase-acceptance`, published with this handoff |
| Status | Published; recipient acknowledgment pending |

Read the [art base sets plan](../../../../plans/_archive/completed/2026-12-10-art-base-sets.md)
(Queue focus) and the [design](../../../../design/art-base-sets.md). This file
points to them; it does not restate them. The earlier
[base-set baseline handoff](../2026-12-15-base-set-baseline/README.md)
holds the BS5a history.

**Superseded December 22:** use the
[art and prototype continuation](../../../2026-12-22-art-workflow-vnext/README.md)
for the current BS1e → BS1d → BS5a order, the Harbor branch-closeout gate
and the separate-branch AT20 prototype direction. This document preserves
the December 20 snapshot only.

## Work

- **Done and verified (installed structure, not visual acceptance):**
  - BS5a for Drakn Sisters and Angel Primes, the drift settlement, and the
    December 19 wardrobe body-showcase pass (`99a92be4c9`).
  - Deployed with selected inputs kept. Final dry runs on December 19 were
    all aligned: Drakn Sisters 22,352, Drakness 2,251, Angel Primes 29,242,
    Sovereign Females 2,354, Sovereign Test (Sarazin) 2,131.
- **Entry gate:** the user is copying the latest Universes to this machine
  (about an hour from December 20, 14:57). Do not read or write Universe
  paths until the user says the copy is finished.
  - The baseline is the Sovereign Females gallery in
    `sovfem-1209-l3-20261219-01`, which replaces `mw-cast-l3-20261217-01`.
    It holds Sisters, Angels, Models, Prospects and other categories.
  - Once the copy is done, confirm the folder is present and complete
    (read-only), then record its exact path in BS0b. Done December 20: the
    gallery check passed, with 32,364 files matching the source. See BS0b
    for the photo-ID matches; Female's photo still needs a source.
- **Next, in order (Queue focus):**
  1. **BS0b images**, once the copy is finished:
     1. Fix `photos` in `workflows/workspaces.json` against the new
        baseline; one Sister's filenames were corrected upstream.
     2. Regenerate the repository workflows.
     3. Preview the workspace photo retarget, then apply it with backups.
     4. Adopt the `Sisters/Angels/Models` input layout only once the user
        calls it final.
     5. Cross-category test: assign Sarazin to the model `petra_cole` from
        the new baseline. Preview the Sovereign Test changes before applying
        them, and deploy Sarazin explicitly.
     The 15 hero-prefixed photos in the Drakn Sisters and Angel Primes
     inputs are interim copies from `mw-cast-l3-20261217-01`.
  2. **BS1e:** rerun the read-only prototype audit as v3f against the
     settled library, replacing v3e. Then hold the user's review, including
     the 41 element-gated Sister pieces.
  3. **BS1d:** implement the unified model in the generator.
  4. **BS5a:** migrate Drakn Bound, the last human set. Its workspace is
     still `planned`.
- **Open discussions with the user:**
  - Angelica's Prime swimsuit and studio bikini overrides.
  - The heels rename.
  - Angel Primes' 63 kept overrides.
  - Hero-owned garments (about 193 files under `data/art/heroes`), reviewed
    item by item against the user's open-cut rules.
- **Holding:** BS8c (dynamic output naming, trialled in Sovereign Test when
  the user chooses) and AT18 (backup and `tmp` cleanup; preview, then user
  approval).

## Authority

- Allowed:
  - Repository edits to art data, prompts, workflows and docs within the
    tasks above.
  - Workspace deploys for the five active workspaces, after a dry run the
    user has seen.
  - Commit and push of completed work, following the planning agreement's
    checklist.
- User-only:
  - Visual acceptance.
  - The final input layout.
  - Adopting V2 or dynamic naming.
  - Any deletion of backups or `tmp`.
  - Design changes to recipes or overrides.
- Never:
  - Renders or Production photo-library changes.
  - An unfiltered `sovereign-test` deploy (it includes Nizaras); target
    Sarazin explicitly.
  - Editing hand-curated hero JSON without the user.

## Evidence

- Validation on December 19: generator unittests 204 OK; `bin\check.cmd`
  exit 0. The December 20 docs commit also passed `bin\check.cmd`.
- Logs (retained local evidence) are in
  `_local\evidence\deploy-audit-1218\`, which also holds
  the held `ws_photo_retarget.py` (preview by default). Wardrobe edit logs
  are in `_local\evidence\wardrobe-audit\`.
- Deploy backups from December 19 are under
  `B:\Sovereign Territories\_backup\<stamp>\`. That root is being sunset
  (AT18).

## Processes

None running from this stream. Do not start heavy `B:` I/O while the
Universe copy is in progress.

## Exceptions

- On December 19, some edits were reverted to HEAD by an unknown writer at
  11:52; they were redone and committed. The user also edits Markdown on
  another machine, so pull first and reconcile any conflicts.
- The count of old-photo references per hero (79 vs 42) was never
  confirmed. Re-measure it during the BS0b retarget.

## Resume

```text
git pull --ff-only
cmd /c bin\todo.cmd
python tools\workflows\comfy_workflows.py deploy --group G --engine both     (dry run, read-only)
```

No reset or intake is needed. Run long deploys attached and verify each
with a fresh dry run.
