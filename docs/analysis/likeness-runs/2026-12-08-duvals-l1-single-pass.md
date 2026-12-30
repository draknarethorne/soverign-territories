# Duvals, Dec 8: L1 single-pass run

Second Universe run of the L1 code for
[L1 trusted rebase correct](../../plans/_archive/completed/2026-12-02-likeness-delivery.md#milestones).
It uses the same code as the
[Most Wanted single-pass run](2026-12-08-mw-l1-single-pass.md). The input is
the user's hand-curated Duvals intake, run on its own to show how much
cross-over remains between Mauve and Molly Duval before more manual sorting.

## Setup

| Field | Value |
| --- | --- |
| Universe | `duvals-20261208-01`, new empty disposable Universe; no earlier Universe data reused |
| Library root | `B:\Sovereign Territories Universes\duvals-20261208-01\Sovereign Territories Sandbox\Working` |
| Input | `B:\Sovereign Territories Intake\Duvals 2026-12-05`: 134 photos in two named folders (Mauve Duval 30, Molly Duval 104), plus four `.txt` notes that were not imported and remain in the intake folder |
| Workflow/profile | `normal-rebase.cmd` (SIMPLE), `--profile lean --fresh-source-release --trusted-named-intake --reconsider-holds --disposable-no-backup`; explicit `--cache <Working>\_likeness\general\cache.json` on apply |
| Preparation workers | 2 (`--preparation-workers 2`), as in the MW run; the machine configuration was not changed |
| Code | Same as the MW run: `17102a608` plus the uncommitted L1 worktree (`git diff` SHA-256 `c12ac464…489f`, `source_cleanup.py` `e15abeaf…d15d`) |
| Machine | Harbor |

| Evidence | SHA-256 |
| --- | --- |
| Universe manifest | `4e62ffc20f0c39f27eb0fe3c184a53778ff9cc2d87cdf56c3f39d1ff2cb37d3d` |
| Preview receipt `_reports\runs\normal-rebase-duvals-20261208-01-preview.json` | `8d03c4c4b0b6ea415ff03b898717e92167c5927c9e6971b10c8414bb4bddc76d` |
| Applied receipt `_reports\runs\normal-rebase-duvals-20261208-01.json` | `85d909671b2b4cee5e1ce5ffc83427f677dab8d25cd8e04592d28cbbbaaa8368` |
| Installed catalogue `.likeness-library.json` | `cf988023d72cfcced4ff057f530ad503af8bc1744306b14aa338920aee468629` |
| Console logs | `_reports\runs\console\` |

## Measurements

| Operation / phase | Preview (s) | Apply (s) |
| --- | ---: | ---: |
| Wall | 174 | 175 |
| Accepted-profile preparation (2 workers) | 157.8 | 1.0 (reused) |
| Fresh source measurement | 10.0 | 11.0 |
| Trusted reference build and assessment | 3.3 | 3.2 |
| Single-pass admission | 0.5 | 0.5 |
| Nonmoving audit | 0.0 | 0.0 |
| Publication | not run | 157.4 |
| - product and workflow staging | | 101.6 |
| - viewer finalization and report binding | | 42.8 |
| - filesystem publication | | 9.3 |

Universe size after apply: 1.06 GB (Models 0.20, Various 0.05,
`_processing` 0.11, `_reports` 0.69).

## Outcome

| Source folder | Own Gallery | `Various\review` |
| --- | ---: | ---: |
| Mauve Duval | 27 | 3 |
| Molly Duval | 53 | 51 |

- Trusted assessment: 80 supported, 54 hold. There were no rival placements.
  Every hold went to `Various\review` with the reason "supplied photo
  requires identity review". No photo reached the other sister's Gallery.
- Molly's 51 holds: 50 did not independently qualify for her (own score from
  -0.176 to 0.148, median 0.073; 24 below 0.05). One lacked single-face
  quality. Her 53 supported photos scored from 0.154 to 0.485, median 0.248.
- Mauve's three holds scored 0.098 to 0.131 for her.
- No folder was unformed. Both folders bound to their Models identities.
- The catalogue has 134 photos, 2 people and 80 protected photos.
- The nonmoving audit raised 34 flags (29 orange, 5 red): 33 for Molly and
  1 for Mauve. Nothing was moved.
- Four emptied named source folders were removed. There were no cleanup
  warnings and no publication block.
- `normal-rebase --check` and `people-gallery --check` passed.

## Reading

Molly Duval's folder is the main item to curate. About half of it does not
match the Molly identity that her stronger photos define. The scores are
low against Mauve too (-0.207 to 0.073, median -0.113, none at 0.15 or
above), so these are not Mauve photos. They are weak or different-person photos inside
Molly's folder. The run behaved as intended: these photos wait as warnings
in Review, and the Gallery is not blocked.
