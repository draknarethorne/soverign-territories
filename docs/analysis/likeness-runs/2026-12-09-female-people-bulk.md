# Female and People, Dec 8-9: overnight bulk runs

Two fresh, disposable Universes, run one after the other on Harbor with no
earlier metadata reused. Both intakes were preflight-clean: cross-person
duplicates and unprocessable files had been set aside beforehand (see the
[delivery plan](../../plans/_archive/completed/2026-12-02-likeness-delivery.md) parking list).

| Field | `female-20261208-01` | `people-20261208-01` |
| --- | --- | --- |
| Input | `Female 2026-12-08`, 1,722 photos, 56 folders | `People 2026-12-08`, 944 photos, 45 folders |
| Code | `189b98c8d` + worktree (red gallery-nonvoting rule) | Same |
| Profile | SIMPLE `normal-rebase`, LEAN, 2 workers | Same |
| Preview | 3,181 s | 1,284 s |
| Apply | 2,831 s (publication 2,253 s) | 1,327 s (publication 1,147 s) |
| Checks | Receipt 17 s, people gallery 169 s | Receipt 8 s, people gallery 91 s |
| Total wall | 1 h 43 min | 45 min |
| Storage | 21.46 GB | 11.71 GB |
| Result | All passed; not blocked; 112 empty source folders removed | All passed; not blocked; 90 empty source folders removed |

## Placement

| | Female | People |
| --- | --- | --- |
| Catalogue | 1,722 photos, 55 people, 1,633 protected | 943 photos (1 same-person duplicate archived), 43 people, 865 protected |
| Assessment | 1,634 supported, 61 held, 25 rivals | 865 supported, 65 held, 2 rivals |
| Held because of face quality | 55 | 64 |
| Held for low own score | 6 | 1 |
| Audit flags (warnings) | 73 (71 orange, 2 red) | 6 (orange) |

Most Female rivals come from Aria Laurent (7) and Sienna Blake (7). They wait
in the rival's Review. Catalina Moreno (People) has 18 held photos, the most
in either run.

## Review items

Three folders had only 2 usable photos, too few to form a named identity.
Their usable photos went through ordinary admission and matched another
identity's frozen core strongly enough to enter that identity's Gallery. This
is the same pattern as Katia → Lora Cross in the
[Most Wanted baseline](2026-12-08-mw-baseline.md).

| Source folder | Usable | Placed in |
| --- | --- | --- |
| Alex Mira (Female) | 2 | Sofia Varela Gallery 1, Sofia Varela Review 1 |
| Hunter Toti (People) | 2 of 9 | Trish Christakis Gallery 2; 7 quality holds to Various/review |
| Mila Vasari (People) | 2 | Anna Luna Gallery 2 |

These are either real cross-over identities or source-curation issues for the
user to check.

## Timing observations

- Publication dominates apply. Product and workflow staging took 1,553 s
  (Female) and 761 s (People); viewer finalization took 559 s and 312 s.
- Assessment references took 403 s for Female's 55 identities, against 87 s
  for People's 43 identities.
- People's preview spent 1,113 s on accepted-profile preparation. The named
  stage timers for Female's preview add up to about 580 s of its 3,181 s.
  The rest has not been attributed yet; read the preview log before drawing
  tuning conclusions.
