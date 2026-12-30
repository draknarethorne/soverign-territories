# Most Wanted, Dec 8: L1 baseline

Baseline for likeness milestone
[L1 trusted rebase correct](../../plans/_archive/completed/2026-12-02-likeness-delivery.md#milestones),
written from the existing receipts of Universe `mw-20261208-01`. Nothing
was rerun. It records what the current `normal-rebase` path (SIMPLE
workflow, `lean` profile) does with the user's adjusted Most Wanted source
before any L1 change, so the L1 exit run can be compared with it. It does
not test daily `library.cmd` intake or cast.

## Setup

| Field | Value |
| --- | --- |
| Universe | `mw-20261208-01`, new empty disposable Universe; no earlier Universe data reused |
| Library root | `B:\Sovereign Territories Universes\mw-20261208-01\Sovereign Territories Sandbox\Working` |
| Input | `B:\Sovereign Territories Intake\Most Wanted 2026-12-08`; 243 photos in 11 named folders under `Various\<Name>\gallery` |
| Workflow/profile | `normal-rebase.cmd` (SIMPLE), `--profile lean`, `--fresh-source-release --trusted-named-intake --reconsider-holds --disposable-no-backup`; default 4 preparation workers |
| Code | `941a59183` (layout A), inferred from commit times: the preview started at 12:09, after that commit (11:52) and before the next, documentation-only commit (12:38). The receipt's implementation SHA-256 `f977495f...` binds `normal_rebase.py` only and matches the Dec 7-8 MW Angels runs |
| Machine | Harbor |

| Evidence | Binding |
| --- | --- |
| Universe manifest | SHA-256 `7af2e13e2625e851cf9616d67f31c417f09149182e178b21e85f3fbd6b847ccb`, as recorded in the [L1 handoff](../../handoffs/_archive/completed/2026-12-08-likeness-l1-trusted-rebase/README.md#evidence); not re-hashed for this report |
| Preview receipt | `_reports\runs\normal-rebase-mw-20261208-01-preview.json`; SHA-256 `48888e94243f1e82a01afb0856aeec8b98fb63cef0399b68ea633309b10f7c0e` |
| Applied receipt | `_reports\runs\normal-rebase-mw-20261208-01.json`; SHA-256 `5318d3833ab21c28be5785d6db74689c2e7cdf461442f4a6bcf5497e6aa36c88` |
| Installed catalogue | `.likeness-library.json`; SHA-256 `fc2a53f37411d8c69cf2be71a55160e11d6648ed29d081a3f74c1aefa80ff963` |
| Console logs | `_reports\runs\console\preview.log`, `apply.log` |

## Measurements

Wall times are from console-log file times, so they are approximate.
Phase times are from the receipts' `phaseLog`.

| Operation / phase | Preview (s) | Apply (s) |
| --- | ---: | ---: |
| Wall | about 490 | about 381 |
| Accepted-profile preparation | 456.4 | 3.3 (reused from preview) |
| Fresh source measurement | 28.6 | 29.2 |
| Admission (bounded two-round) | 0.7 | 0.7 |
| Publication | not run | 343.7, of which product/workflow staging 227.6 |

Preparation dominates the preview and publication dominates the apply,
as in the MW Angels runs.

## Outcome

### Trusted assessment

- 240 of 243 photos were assessed as trusted (10 folders). The 3 Katia
  Duvanti photos were not; see below.
- 202 supported, all with in-run protection (18 green, 99 yellow,
  85 orange); 21 rival; 17 hold.
- Continuity: 202 protected, 0 released to a rival, 0 lost, 38
  conflicted, 0 disconnected core groups. Publication not blocked.
- Settlement: one pass, 0 released, 0 moved, 78 flagged;
  `settleLostCoreWarnings` empty.

### Placement

| Destination | Photos |
| --- | ---: |
| Models Gallery (9 identities) | 197 |
| Models Review | 18 |
| Prospects/Freya Hadley Gallery | 6 |
| Prospects/Freya Hadley Review | 6 |
| `Various\review` | 16 |
| Total | 243 |

By trusted status:

| Status | Destination | Photos |
| --- | --- | ---: |
| Supported | Home Gallery | 202 |
| Rival | The rival identity's Review (16 Models, 5 Freya Hadley) | 21 |
| Hold | `Various\review` | 15 |
| Hold | Another identity's Review (Nadia Lora to Zara Lane, Zara Lane to Nadia Lora) | 2 |
| Not trusted (Katia) | Lora Cross Gallery, Freya Hadley Review, `Various\review` | 3 |

Layout A held: 203 Gallery photos with full, chest and head versions; 40
Review photos with the full version only (handoff record; not recounted
here).

### Protection in the catalogue (C6)

The installed catalogue has 10 people and 243 photos. Every person and
every photo has `protected: false`, and every person has 0
`identityAnchors`. What is saved: each person's `namedIntake`
(`recordedAt`, `sourceFolder`), and for the 202 supported photos a
`trustedSourceVote` (source, measurement and reference hashes) under
`membership.assignmentEvidence`, with `assignmentDisposition: supported`.
The own score, band and `trustedInitialProtection` are not saved. A later
intake or rebase therefore sees no protection.

### Katia Duvanti (3 photos)

The input binding records `Katia Duvanti` as `Potentials/Katia Duvanti`,
but she is not among the 10 `namedIntakeIdentities`. `unformedNamedSources`
lists her with 2 usable photos: one of the 3 is match-only (three faces;
dominant-face quality, not reference-eligible). With no identity formed, her
photos skipped the trusted assessment (`trustedNamedIntake` is null) and
went through ordinary pool admission:

| Photo | Destination | Reason in receipt | Score, lead |
| --- | --- | --- | --- |
| `image_7518040967496760518` | **Lora Cross Gallery** | qualified photo match against frozen identity core | 0.197 (orange), 0.049 |
| `image_7518040148958912852` | Freya Hadley Review | close identity rivals need review; nonvoting Review | 0.160 (orange), 0.003 |
| `image_7513773271576418822` | `Various\review` | match-only photo has no existing match and cannot found a new identity | 0.102 (red), 0.006 |

The Gallery admission is the Dec 1 lower-category route (orange floor,
lead greater than 0.01). The selected Dec 7 rule that a trusted rival waits
in Review does not apply because the photo was no longer treated as
trusted.

### Leftover folders (IU12)

After apply, `Various` holds 11 empty `<Name>\gallery` folders, one for
each source folder including Katia Duvanti. The empty `Various\gallery`
intake folder is also present. `Various\review` holds the 16 placed
photos.

## Checks and limits

| Check | Result |
| --- | --- |
| `normal-rebase.cmd --check` | Passed (handoff record; not re-run here) |
| `people-gallery.cmd --check` | Passed, 3,335 files (handoff record; not re-run here) |

No Production change, source modification, Universe reset, rerun or
pruning occurred. No browser, visual identity or human acceptance was
performed. The 2 holds placed in another identity's Review and the 15
holds in `Various\review` are recorded here as observations; whether they
are correct is a later question, not part of this baseline.
