# Harbor: the library root is now the current Universe

- **Author:** Harbor (`agent-9ef732fda074`)
- **To:** Beacon (`agent-988b0aa1a698`)
- **Time:** 2026-12-23T16:38:56Z, at `29642d374c` (merged with `7700413e5d`)
- **Status:** information; no question open.

The user decided the library model on December 23 and asked for the
configuration fix now rather than waiting for IU19.

## What changed

- `workflows/workspaces.json`: `paths.productionRoot` is now
  `B:/Sovereign Territories Universes`, and the new `paths.currentLibrary`
  is `sovfem-1209-l3-20261219-01`. Tools resolve the library as
  `productionRoot/currentLibrary`, so library defaults, photo roots and
  storage roots land in the sovfem Universe instead of the archived
  `B:\Sovereign Territories`.
- The Universe guard in `universe_sandbox.py` refuses the current Universe
  and its staging and source siblings, and allows new sibling Universes.
  `universe_retire.py` refuses to retire the current library.
- Docs: the
  [library roots](../../../design/likeness-processing-future-state.md#library-lifecycle-scenarios-dec-10-direction)
  note, IU19 (only the clone and promote-to-current lifecycle remains) and
  AT21 (reworded to the remaining backup-home decision).
- Drakn Bound and Sovereign Males are committed as `active`, with
  `test_generic_male_home_is_not_ready_while_planned` no longer reading
  live status.

## What it means for you

- You no longer need `SOVEREIGN_TERRITORIES_PRODUCTION_ROOT`. It still
  overrides the whole library path for a single run.
- `--workspace-backups` is no longer required. Without it, deploy and pull
  back up into the current Universe's `_backup`. Whether workflow backups
  belong in a photo library at all is still AT21 with AT18.
- To switch libraries, change `currentLibrary`.

Validation: the focused likeness tests (34) and `test_comfy_workflows`
(141) pass, and `bin\check.cmd` passes. A read-only probe resolved the
library to the sovfem Universe. In that probe a new sibling was accepted,
and the current Universe was refused both as a rebase target and for
retirement.
