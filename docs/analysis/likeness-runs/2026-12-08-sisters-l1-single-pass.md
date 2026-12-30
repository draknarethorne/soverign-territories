# Sisters, Dec 8: L1 single-pass run

Fourth Universe run of the L1 code for
[L1 trusted rebase correct](../../plans/_archive/completed/2026-12-02-likeness-delivery.md#milestones),
using the same code as the
[Most Wanted single-pass run](2026-12-08-mw-l1-single-pass.md). The input is
the user's hand-curated Sisters intake, run on its own. Its cross-over
identities were synced with Most Wanted by hand before the run.

## Setup

| Field | Value |
| --- | --- |
| Universe | `sisters-20261208-01`, new empty disposable Universe; no earlier Universe data reused |
| Library root | `B:\Sovereign Territories Universes\sisters-20261208-01\Sovereign Territories Sandbox\Working` |
| Input | `B:\Sovereign Territories Intake\Sisters 2026-12-05`: 1058 photos in 10 named folders, plus 20 `.txt` notes that were not imported and remain in the intake folder |
| Workflow/profile | `normal-rebase.cmd` (SIMPLE), `--profile lean --fresh-source-release --trusted-named-intake --reconsider-holds --disposable-no-backup`; explicit `--cache <Working>\_likeness\general\cache.json` on apply |
| Preparation workers | 2 (`--preparation-workers 2`); the machine configuration was not changed |
| Code | Same as the MW run: `17102a608` plus the uncommitted L1 worktree (`git diff` SHA-256 `c12ac464…489f`, `source_cleanup.py` `e15abeaf…d15d`) |
| Machine | Harbor |

| Evidence | SHA-256 |
| --- | --- |
| Universe manifest | `eb4bd3035bb8595f96016ee57b8411212899f1b501066d40ab2f4bac96227b48` |
| Preview receipt `_reports\runs\normal-rebase-sisters-20261208-01-preview.json` | `7004cd53b8ce44a95fd09b341975d90046217de718039b8ef4d68889bb81d6ea` |
| Applied receipt `_reports\runs\normal-rebase-sisters-20261208-01.json` | `0932ee013c6266149fce33621e2a70b4633454f24579e336672b20b0e66c55bd` |
| Installed catalogue `.likeness-library.json` | `bf88a811ad98c32c927ba9b5c3b96c3fc3b05508fafd0e5cfe160e717427f6d6` |
| Console logs | `_reports\runs\console\` |

## Measurements

| Operation / phase | Preview (s) | Apply (s) |
| --- | ---: | ---: |
| Wall | 1622 | 2086 |
| Accepted-profile preparation (2 workers) | 1266.4 | 10.9 (reused) |
| Fresh source measurement | 75.2 | 76.8 |
| Trusted reference build and assessment | 259.1 | 257.4 |
| Single-pass admission | 4.6 | 4.6 |
| Nonmoving audit | 0.0 | 0.0 |
| Publication | not run | 1718.8 |
| - product and workflow staging | | 1278.3 |
| - viewer finalization and report binding | | 348.8 |
| - filesystem publication | | 58.0 |

Trusted assessment grows faster than linearly with library size: 3.3 s for
134 photos (Duvals), 77.5 s for 742 (Angels) and 259 s for 1058 (Sisters).
Publication staging remains the dominant cost (74% of publication).
`people-gallery --check` took 128 s. Universe size after apply: 10.98 GB
(Models 2.81, Various 0.04, `_processing` 1.03, `_reports` 7.08).

## Outcome

| Source folder | Own Gallery | `Various\review` | Another identity's Review |
| --- | ---: | ---: | --- |
| Amelia Morgan | 94 | | |
| Auriela Blake | 44 | 7 | |
| Elena Luxe | 34 | | |
| Jade Santos | 101 | | Elena Luxe 1, Natti Nova 1 |
| Lia Lujan | 89 | | |
| Maisie Savannah | 328 | 21 | Natti Nova 32, Lia Lujan 4, Amelia Morgan 2, Seleene Cruz 2, Zara Lane 1, Auriela Blake 1, Molly Duval 1 |
| Molly Duval | 103 | 1 | |
| Natti Nova | 56 | 3 | Auriela Blake 2 |
| Seleene Cruz | 90 | 5 | Natti Nova 3, Molly Duval 1 |
| Zara Lane | 30 | | Amelia Morgan 1 |

- Trusted assessment: 969 supported, 52 rival, 37 hold. No photo reached
  another identity's Gallery.
- Holds: 20 lack eligible single-face quality (Auriela Blake 7, Maisie
  Savannah 5, Seleene Cruz 4, Natti Nova 3, Molly Duval 1). 17 did not
  independently qualify (Maisie Savannah 16, Seleene Cruz 1).
- **Maisie Savannah and Natti Nova overlap.** 32 photos in Maisie's folder
  score as Natti Nova: Natti 0.157 to 0.430 (median 0.220), Maisie -0.144
  to 0.114 (median -0.024). Maisie's supported photos score a median of
  -0.111 against Natti, so the two identities are well separated. These
  32 photos are most likely Natti Nova filed under Maisie.
- No folder was unformed; all 10 bound to their Models identities.
- The catalogue has 1058 photos, 10 people and 969 protected photos.
- The nonmoving audit raised 66 flags (63 orange, 3 red). Most are for
  Maisie Savannah (46); Natti Nova has 9 and Seleene Cruz 7. Nothing was
  moved.
- 20 emptied named source folders were removed. There were no cleanup
  warnings and no publication block.
- `normal-rebase --check` and `people-gallery --check` passed.

## Reading

Maisie Savannah's folder is the main item to curate. About 64 of its 392
photos wait in Review, 32 of them in Natti Nova's. Auriela Blake's seven
quality holds are the next largest group. All of them wait as warnings in
Review, and the Gallery is not blocked.
