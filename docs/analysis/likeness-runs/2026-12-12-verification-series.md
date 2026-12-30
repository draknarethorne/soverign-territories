# Dec 12 verification series: tightened A15 and unformed holds

Six fresh disposable Universes ran sequentially on Harbor. All preview,
apply, receipt checks and Gallery maintenance checks exited 0. No
Production files or external intake sources were changed.

## Setup and receipts

- Code pinned to `3dfbc2e6ff`; incoming art-documentation commits were not
  merged during the series. Likeness runtime is unchanged from `f1c49f0a3b`.
- All new roots: `B:\Sovereign Territories Universes\<Universe>`.
- All sources: `B:\Sovereign Territories Intake\<Input>`.
- Each used empty Universe staging, `females-v1` centering, LEAN,
  `--fresh-source-release --trusted-named-intake --reconsider-holds
  --disposable-no-backup`. Configured preparation defaults: four workers,
  eight threads per worker. ComfyUI was closed before starting; about
  19.9 GiB physical memory was free.
- No old cache, catalogue, preparation or history seeded a new Universe.
  Apply's normal verified reuse of its own preview is not cross-run reuse.
- Receipt paths: `<root>\_reports\runs\normal-rebase-<runId>-preview.json`
  and `normal-rebase-<runId>.json`. The superset run ID is
  `sovereign-females-20261212-01-01`; other run IDs equal their Universe names.
- Logs, step wall times and comparison JSON are preserved beside receipts
  in `<root>\_reports\runs\console-series-20261212`.
- Reset-only transactions retain no rollback/source backup. External
  originals remain in the intake. No reset or cleanup was performed.

| Universe | Input | Photos staged | Baseline |
| --- | --- | ---: | --- |
| `sovereign-females-20261212-01` | `Sovereign Females 2026-12-09` | 3,641 | `sovereign-females-20261210-02` |
| `people-20261212-01` | `People 2026-12-08` | 944 | `people-20261208-01` |
| `mw-20261212-01` | `Most Wanted 2026-12-08` | 243 | `mw-20261209-01` |
| `duvals-20261212-01` | `Duvals 2026-12-05` | 134 | `duvals-20261210-02` |
| `female-20261212-01` | `Female 2026-12-08` | 1,722 | `female-20261210-01` |
| `combined-20261212-01` | `Soverign Territories 2026-12-09` | 1,964 | `combined-20261210-02` |

The superset was deduplicated before this series: 45 fewer physical photos
than its baseline preview. All six preflights passed.

## Results and placement differences

| Run | Catalogue photos | Identities | Protected / core-use | A15 moves | Unformed photos held staged |
| --- | ---: | ---: | ---: | ---: | ---: |
| Superset | 3,641 | 81 | 3,434 / 3,434 | 6 | 5 |
| People | 943 | 43 | 868 / 868 | 0 | 11 |
| Most Wanted | 243 | 10 | 229 / 229 | 1 | 3 |
| Duvals | 134 | 2 | 129 / 129 | 0 | 0 |
| Female | 1,722 | 55 | 1,637 / 1,637 | 5 | 2 |
| Combined | 1,964 | 29 | 1,842 / 1,842 | 1 | 3 |

- **Superset:** A15 moves fall from 14 to 6. Eight photos stay home under
  the tightened own-score requirement: Paola Salozar 4, Anya Sloane 2,
  Gylain Welmont 2. Gylain moves from Potentials to Prospects after
  retaining her photos (four additional same-identity category changes).
  Alex Mira's 2 photos and Katia Duvanti's 3 stay staged.
- **People:** Hunter Toti's entire 9-photo folder stays staged (only 2
  usable photos), as do Mila Vasari's 2 photos. The old matcher no longer
  puts their usable photos into Trish Christakis or Anna Luna. Three other
  photos return from another identity's Review to their supplied Gallery:
  Gui Busetto, Hannah Batha and Catalina Moreno. These are current trusted
  band outcomes against the older Dec 8 rules, not A15 moves. One
  same-person duplicate remains archived: 944 sources, 943 catalogue rows.
- **Most Wanted:** 26 distinct preview destination differences against
  its older Dec 9 baseline; 3 are Katia's staged holds and 23 are current
  trusted home/category outcomes. One A15 move remains. This baseline
  predates several band-rule changes, so it is not an isolated test of
  the last two changes.
- **Duvals:** no destination differences. Catalogue identity, membership
  status/disposition, core-use, protection and entry origin are identical
  photo by photo to its Dec 10 baseline.
- **Female:** 14 distinct destination differences: 8 A15 reversals, 4
  Gylain category changes and Alex Mira's 2 staged holds.
- **Combined:** only Katia's 3 photos change destination. Catalogue
  identity, status/disposition, core-use, protection and entry origin
  match its baseline for every other photo.

Every admitted membership has entry provenance. Unformed staged photos
have no admitted membership/entry; their hold reason is explicit. Five
superset hold rows appear twice in the scratch comparison's change list
(normalization and hold evidence); the superset has **17 distinct**
destination changes, not 22.

The preview guard found no publication blocks, unresolved duplicate IDs,
unformed placement moves or cross-identity Gallery placements lacking
qualifying protected A15 evidence. Installed receipt and Gallery checks
then passed. These checks do not certify human identity or crop quality.

## Measured wall time

Seconds, rounded; no repeat trials.

| Run | Preview | Apply | Receipt check | Gallery check | Apply publication phase |
| --- | ---: | ---: | ---: | ---: | ---: |
| Superset | Not separately timed | 6,220 | 36 | 338 | 5,783 |
| People | 943 | 1,141 | 8 | 79 | 1,043 |
| Most Wanted | 446 | 352 | 4 | 23 | 322 |
| Duvals | 115 | 172 | 1 | 12 | 158 |
| Female | 1,747 | 2,237 | 15 | 145 | 2,047 |
| Combined | 1,990 | 2,813 | 18 | 173 | 2,611 |

Publication still dominates apply (about 91-93%). Superset reference
assessment is 38 s in apply; People 5.7 s, Female/Combined about 12 s.
This points toward publication as the next measured performance slice,
not a new rule or permission to tune it during acceptance.

People's older preview/apply were 1,284/1,327 s; Duvals 168/197 s;
Female 2,796/2,310 s; Combined 2,802/2,952 s. Worker counts differ (old
runs used two), inputs differ for the superset, and no controlled repeated
timing or memory/I/O campaign was run. Do not call this a measured
algorithmic speedup.

## Remaining gates

- Browser acceptance and human identity/crop review were not performed.
- Step 2 of the unformed rule (Potentials and red border) is not implemented.
- Sisters/Angels character-marker handling, promotion and clone/rebase
  lifecycle remain later work; these runs process trusted names as Models.
- Review this evidence with the user before selecting the next delivery
  slice. No milestone is closed merely because the command series passed.

Baseline evidence:
[Dec 10 verification](2026-12-10-verification-reruns.md),
[Dec 8-9 People/Female](2026-12-09-female-people-bulk.md),
[Dec 9 Most Wanted](2026-12-09-mw-rival-rule.md).
