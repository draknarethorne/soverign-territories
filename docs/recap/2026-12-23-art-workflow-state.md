# Dec 23: art workflow state and Phase 1 close-out

**Status:** the base-set generator, table-driven scenes and Workflow V2 are
in place and verified. Phase 1 of the
[base-set plan](../plans/_archive/completed/2026-12-10-art-base-sets.md#phase-1-rescope-and-exit-december-22)
cannot close yet: the user's ComfyUI review and photos remain. The last
code task, retiring the kits and scaffolders, was done December 23. Tasks are owned by that plan; this recap is a snapshot.

## Where things stand

| Area | State | Evidence |
| --- | --- | --- |
| Base sets | Every human set composes from `_base_sets`: Drakn Sisters, Angel Primes, Drakn Bound, Sovereign Females, Sovereign Males and Sovereign Test. Sovereign Dawn, Elder Dragons and the brand set wait for bases that do not exist yet (BS6, [Phase 1a](../plans/2026-12-22-art-base-sets-phase-1a.md)) | BS5a notes; `validate_data` OK |
| Drakn Bound | Migrated in the repository (slug folders, 10 Prime overlays, head framing from the male base) and now deployed | `_local\evidence\bs5a\drakn-bound-report.txt`; user review pending |
| Table-driven scenes | BS1g done. 8 table recipes replace the 86 scaffold-made scene files; picks are in `_scene_picks.json`, materials in `_settings/materials.json`, and an uncovered hero is an error | 86/86 cards equal; 0 prompt and 0 workflow changes; commit `c514e0c165` |
| Workflow V2 | Every active workspace was rebuilt from the repository (the "flash"): V2 workflows, `_templates`, `_custom\<Kind>`, no `_static`, no `zz_` folders. The V2 templates take the user's layouts; Flux, B Pose and MageFlow are archived; video naming works | BS8c5, BS8c6, BS8c8 and BS8c10 closed; follow-up deploy previews all aligned |
| New workspaces | Sovereign Males (401 workflows) and Drakn Bound (3,840) deployed on this machine Dec 23 with Folder Queue nodes; previews aligned | `020a6dbe45` receipt |
| Kits and scaffolders | Retired December 23 (BS2c, BS3c): all 32 `_kits`, the 7 scaffold modules and `template_paths.py`, the 4 launchers, `check_kits`. The only kit-unique values were stale showcase effects texts that the shared elemental pieces cover. The pose-variant tests use the base-set variants | `test_gen_prompt_extends`, `test_base_sets`, `test_cli_surface` OK; `bin\check.cmd` passed |
| Harbor | Reproduced Beacon's generation and deploy byte for byte and deployed all 9 workspaces; the library root is now `paths.currentLibrary`. His cast markers read `_hero.json` (`dde85a640a`), so nothing reads `_kits` | [collab thread](../collab/2026-12-22-harbor-beacon-sync/README.md) |

## Is it stable enough to close?

Assuming the user's validation passes: yes for the model. The generator,
the table recipes and the V2 deploy are each verified by parity checks, and
re-runs report no changes. No known defect blocks closing.

Phase 1 still has unmet exit criteria, so it should not be closed yet:

| Remaining | Owner | Gate |
| --- | --- | --- |
| ComfyUI review of the workspaces, including Drakn Sisters and Angel Primes acceptance and the Drakn Bound comparison (BS0) | User | Validation now under way |
| Folder Queue try (BS8c9) | User | Part of the same review |
| The 15 missing default photos and Female's new photo (BS0b) | User | Supported `inputs` commands |

The table-scene discussion (AT25) is a follow-up, not an exit criterion.

## Retiring other scaffolding

The kits and scaffolders were the required retirement (done). With every
active workspace on V2 and no `zz_` folders or `static` workspaces left
(checked Dec 23), these paths may also be unused. They are candidates for
the user to decide, not decisions:

| Candidate | Why it may go | Why it may stay |
| --- | --- | --- |
| The `static` switch and `_static` mirror code in deploy and pull | No workspace sets `static` | The user keeps `_static` for now (December 23) |
| The legacy `zz_` migration in `deploy --prune-customs` and pull's `zz_` skip | No workspace has `zz_` folders | Retired December 23 at the user's request; a `zz_` folder is still never touched |
| `--workspace-backups` and the `SOVEREIGN_TERRITORIES_PRODUCTION_ROOT` override | `paths.currentLibrary` now names the library | Flag retired as a no-op: workflow backups always go to `<install>\.sovereign\workflow-backups` and auto-prune after 7 days (AT21 closed December 23); the override remains for Harbor's library tools |
| `migrate.py` (set migration) | Its known Phase 1 sets are done | Needed for Sovereign Dawn, Elder Dragons and the brand set in Phase 1a |

The non-V2 stage templates stay: the V2 forms are built from them.

## Order from here

1. The user validates the workspaces (BS0, BS8c9) and reviews Drakn Bound.
2. Done December 23: Harbor's cast-marker change (Q-988b0aa1a698-13) and
   Beacon's kit and scaffolder retirement (BS2c, BS3c).
3. The user places the BS0b photos.
4. Cleanup (AT18: `tmp\` and the old `B:\Sovereign Territories\_backup`
   emptied December 23), the AT25 discussion, then the
   Phase 1 closeout and branch acceptance.
