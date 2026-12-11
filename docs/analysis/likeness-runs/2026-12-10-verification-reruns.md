# Verification reruns, Dec 10: cast-as-Models and entry provenance

These reruns check that a fresh Universe still behaves the same after the
cast-as-Models trusted band path and the entry-provenance record (code
`78c7d8cab7`). Any change other than the expected ones was to stop the
sequence. None did.

## Setup

| Item | Duvals | Combined | Female |
| --- | --- | --- | --- |
| Universe | `duvals-20261210-02` | `combined-20261210-02` | `female-20261210-01` |
| Baseline | `duvals-20261210-01` (`475f87977`) | `combined-20261210-01` (`475f87977`) | `female-20261208-01` (`189b98c8d` + worktree) |
| Input | `Duvals 2026-12-05`, 134 photos | `Soverign Territories 2026-12-09`, 1,964 photos | `Female 2026-12-08`, 1,722 photos |

All Universes are under `B:\Sovereign Territories Universes`, and all inputs
are under `B:\Sovereign Territories Intake`. Each Universe was created
empty and flat. Each run then did `normal-rebase` preview and apply, then
`normal-rebase --check` and `people-gallery --check`. The flags were the
same as in the [Dec 10 reruns](2026-12-10-l2-reruns.md): `--profile lean
--fresh-source-release --trusted-named-intake --reconsider-holds
--disposable-no-backup --preparation-workers 2`, with `females-v1`
centering. Every step exited 0, and publication was not blocked.

The Female baseline is two days older. It predates the retired old engine
(C16), the A15/B2 rival rule, band-only placement and purple-stays-home,
so it is a before-and-after comparison, not a parity check.

## Timings (wall seconds)

| Step | Duvals base | Duvals | Combined base | Combined | Female base | Female |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Preview | 165 | 168 | 2,820 | 2,802 | 3,181 | 2,796 |
| Apply | 196 | 197 | 3,419 | 2,952 | 2,831 | 2,310 |
| Receipt check | 1 | 1 | 18 | 20 | 17 | 17 |
| Gallery check | 13 | 14 | 215 | 185 | 169 | 149 |

Only one run of each was made. The slower baseline applies are not
explained, so do not read these as a speed-up.

## Placement, compared photo by photo with the catalogue

| Measure | Duvals base | Duvals | Combined base | Combined | Female base | Female |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Supported (votes) | 129 | 129 | 1,841 | 1,841 | 1,634 | 1,625 |
| Held | 5 | 5 | 119 | 119 | 61 | 82 |
| Rival (old rival Review) | 0 | 0 | 0 | 0 | 25 | 0 |
| A15 moves | 0 | 0 | 1 | 1 | 0 | 13 |
| Protected in catalogue | 129 | 129 | 1,842 | 1,842 | 1,633 | 1,637 |
| Assessment warnings | 5 | 5 | 120 | 120 | 86 | 95 |

- **Duvals**: identical for every photo (identity, disposition,
  protection, core and vote).
- **Combined**: identical except the two expected purple photos. They now
  stay nonvoting at home (`various_image_7518018567486714009` in Maisie
  Savannah, `7518700111232563623` in Victoria Belzar) instead of going to
  `Various/review`. Maisie Savannah has 387 photos, up from 386, and
  Victoria Belzar 74, up from 73.
- **Female**, 48 changed photos. All follow the band rules:
  - 13 A15 moves. All are green (scores 0.55 to 0.86 for the rival):
    Paola Salozar to Daniela Miranda (4), Nova Lane to Coralie Quinn (4,
    one of which was in Coralie's Review on Dec 8), Lara Aria to Natalie
    Mira (3), Gylain Welmont to Nova Lane (2). These are the source
    cross-overs named in the [Dec 9 run review](2026-12-09-run-review.md).
  - 29 photos that the old rival route sent to another identity's Review
    now stay in their own Gallery. Seven are orange and voting. The rest
    are nonvoting, either red or with a B2 "Rival conflict". Aria Laurent
    keeps 7 and Sienna Blake 7.
  - 4 photos protected on Dec 8 are now nonvoting at home. Two Nova Lane
    photos are red (0.10) with Coralie Quinn yellow (B2). One Coralie
    Quinn photo (0.142) and one Lara Aria photo (0.145) are red.
  - 2 Alex Mira photos, from a folder too small to form an identity (see
    below).

## Entry provenance

Every catalogued photo now carries `assignmentEvidence.entry`:

| Origin | Duvals | Combined | Female |
| --- | ---: | ---: | ---: |
| `trustedFolder` | 134 | 1,960 | 1,707 |
| `trustedRival` (A15, `green-rival-lead`) | 0 | 1 | 13 |
| `nonTrusted` | 0 | 3 | 2 |

## Finding: unformed folders still use the old matcher

The `nonTrusted` photos all come from folders with too few usable photos
to form an identity: Katia Duvanti (3 photos, Combined) and Alex Mira (2,
Female). The old "qualified photo match against frozen identity core" path
spreads them into other identities. Katia's photos went to Victoria Belzar,
Natti Nova and Lora Cross, unprotected. One Alex Mira photo went to Sofia
Varela's Gallery, and the other to Daniela Miranda's Review through "close
identity rivals need review". This is unchanged from the baselines, so it
is not a regression. It is still a path outside the band rule, and the same
kind of path that fragmented the old Production library. It is recorded as
a decision in the [delivery plan](../../plans/2026-12-02-likeness-delivery.md).

## Sovereign Females superset: stopped at preflight

`sovereign-females-20261210-01` used the input `Sovereign Females
2026-12-09` (3,733 files). The Universe step passed in 25 s. The preview
then stopped safely in 27 s, before any processing:

> trusted source content is shared across identities (44)

| Folders sharing identical photos | Photos |
| --- | ---: |
| Adrianna Cruz and Isabel Garcia | 33 |
| Maisie Savannah and Sofia Varela | 7 |
| Anya Sloane and Lara Aria | 4 |

This is the intended cross-identity duplicate guard. The input needs
curation, which is the user's choice: move one copy of each pair to
`_duplicates`, as for the earlier intakes. The log is in
`tmp\sovereign-females-20261210-01\preview.log`.

## Not measured

- Visual acceptance in the browser.
- Memory use.
- Repeat timings.
- Sisters/Angels inputs. None of these inputs has a Sisters or Angels
  folder, so the cast path is first exercised in the L3 Universe.
