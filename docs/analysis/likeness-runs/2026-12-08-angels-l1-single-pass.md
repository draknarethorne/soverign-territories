# Angels, Dec 8: L1 single-pass run

Third Universe run of the L1 code for
[L1 trusted rebase correct](../../plans/_archive/completed/2026-12-02-likeness-delivery.md#milestones),
using the same code as the
[Most Wanted single-pass run](2026-12-08-mw-l1-single-pass.md). The input is
the user's hand-curated Angels intake, run on its own. Its cross-over
identities were synced with Most Wanted by hand before the run.

## Setup

| Field | Value |
| --- | --- |
| Universe | `angels-20261208-01`, new empty disposable Universe; no earlier Universe data reused |
| Library root | `B:\Sovereign Territories Universes\angels-20261208-01\Sovereign Territories Sandbox\Working` |
| Input | `B:\Sovereign Territories Intake\Angels 2026-12-05`: 742 photos in 11 named folders, plus 22 `.txt` notes that were not imported and remain in the intake folder |
| Workflow/profile | `normal-rebase.cmd` (SIMPLE), `--profile lean --fresh-source-release --trusted-named-intake --reconsider-holds --disposable-no-backup`; explicit `--cache <Working>\_likeness\general\cache.json` on apply |
| Preparation workers | 2 (`--preparation-workers 2`); the machine configuration was not changed |
| Code | Same as the MW run: `17102a608` plus the uncommitted L1 worktree (`git diff` SHA-256 `c12ac464…489f`, `source_cleanup.py` `e15abeaf…d15d`) |
| Machine | Harbor |

| Evidence | SHA-256 |
| --- | --- |
| Universe manifest | `06926e9a97c97514e5f26775a1099522ac5a56cc50408b29489da676e0353d76` |
| Preview receipt `_reports\runs\normal-rebase-angels-20261208-01-preview.json` | `f8f0b6e8d43cf095bc76749edcb58b9a2d1d73ef9c14a0b4281e305d92b310a5` |
| Applied receipt `_reports\runs\normal-rebase-angels-20261208-01.json` | `734ee0ca408325c67d636247c7005ee6bbd1fdd9e143d7501ee5fd025bf5f78a` |
| Installed catalogue `.likeness-library.json` | `e9b0afc5187f1689a522d0f78246724ec1020d7e39a73a4be0ec5a8930ab9443` |
| Console logs | `_reports\runs\console\` |

## Measurements

| Operation / phase | Preview (s) | Apply (s) |
| --- | ---: | ---: |
| Wall | 1129 | 1264 |
| Accepted-profile preparation (2 workers) | 979.9 | 6.5 (reused) |
| Fresh source measurement | 59.0 | 60.3 |
| Trusted reference build and assessment | 77.5 | 77.6 |
| Single-pass admission | 1.4 | 1.4 |
| Nonmoving audit | 0.0 | 0.0 |
| Publication | not run | 1103.8 |
| - product and workflow staging | | 783.8 |
| - viewer finalization and report binding | | 251.0 |
| - filesystem publication | | 43.8 |

`people-gallery --check` took 83 s. Universe size after apply: 9.30 GB
(Models 2.30, Various 0.05, `_processing` 0.89, `_reports` 6.03).
Publication staging is the dominant cost: 71% of publication.

## Outcome

| Source folder | Own Gallery | `Various\review` | Rival's Review |
| --- | ---: | ---: | --- |
| Adrianna Cruz | 114 | 5 | Dara Ives 1 |
| Angelica Vale | 46 | 1 | Valentina Rivers 1 |
| Anya Sloane | 117 | 1 | Kylie Voss 1 (hold: Kylie 0.152, Aria Muse 0.143) |
| Aria Muse | 19 | 1 | |
| Dara Ives | 58 | 4 | Victoria Belzar 1 |
| Dara Yates | 54 | 1 | |
| Eva Emily | 66 | 3 | |
| Kylie Voss | 91 | 15 | |
| Mauve Duval | 28 | 1 | Victoria Belzar 1 (hold: Victoria 0.170, Adrianna Cruz 0.167) |
| Valentina Rivers | 32 | 3 | Adrianna Cruz 1 |
| Victoria Belzar | 70 | 4 | Valentina Rivers 1, Mauve Duval 1 |

- Trusted assessment: 695 supported, 41 hold, 6 rival. No photo reached
  another identity's Gallery.
- 36 holds lack eligible single-face quality; 14 of them are Kylie Voss's.
  The other 5 holds did not independently qualify for their folder's
  identity.
- Rivals (own score, then strongest rival):
  - Victoria Belzar: 0.121, Valentina Rivers 0.237.
  - Victoria Belzar: 0.121, Mauve Duval 0.187.
  - Dara Ives: 0.144, Victoria Belzar 0.305.
  - Angelica Vale: 0.063, Valentina Rivers 0.294.
  - Adrianna Cruz: 0.075, Dara Ives 0.267.
  - Valentina Rivers: 0.055, Adrianna Cruz 0.226.
- Two holds went to the closest identity's Review as nonvoting members,
  with the reason "close identity rivals need review". Both had two close
  candidates and neither reached 0.2.
- No folder was unformed; all 11 bound to their Models identities.
- The catalogue has 742 photos, 11 people and 695 protected photos.
- The nonmoving audit raised 46 flags, all orange. Most are for Adrianna
  Cruz (11), Victoria Belzar (11) and Anya Sloane (10). Nothing was moved.
- 22 emptied named source folders were removed. There were no cleanup
  warnings and no publication block.
- `normal-rebase --check` and `people-gallery --check` passed.

## Reading

The Angels intake is largely clean. The items to curate are Kylie Voss's
14 quality holds (likely group or low-quality shots) and the six rivals,
which form a small Victoria Belzar, Valentina Rivers and Adrianna Cruz
cluster. All of them wait as warnings in Review, and the Gallery is not
blocked.
