# Universe series, Dec 4-6

Fresh LEAN runs in empty Universes on Harbor with the machine-default 4
preparation workers. The full table, findings F1-F8 and phase times are in
the [Dec 5 handoff](../../handoffs/_archive/completed/2026-12-05-likeness-current-state-analysis/README.md#run-results-dec-46).
This document keeps the measurements the current state relies on.

| Universe | Photos (folders) | Preview (s) | Apply (s) | Outcome |
| --- | ---: | ---: | ---: | --- |
| `timing-most-wanted-20261204-01` | 248 (11) | 758 | 510 | All checks 0; see [timing baseline](2026-12-04-timing-most-wanted.md) |
| `angels-20261205-02` | 750 (11) | 1,130 | 1,451 | All checks 0; scores measured below |
| `sisters-20261205-02` | 1,062 (10) | 2,895 | 3,580 | All checks 0 |
| `mw-angels-20261205-01` | 910 (20) | 10,975 | exit 1 | [Blocked](2026-12-05-mw-angels-blocked.md) |
| `mw-sisters-20261204-01` | 1,379 (22) | stopped at 34,600 | ? | Stopped by the user; no plan receipt |

## Scores on the applied Angels Universe

Moved unchanged from the current state's score-producer section on Dec 7.

**Measured on the applied `angels-20261205-02` Universe** (read-only; receipt
`_reports\runs\normal-rebase-angels-20261205-02.json`, page
`_reports\library\people_gallery_review.html`, catalogue
`.likeness-library.json`):

- For 700 photos kept in their home Gallery, the **displayed score equals
  the first-pass score** for 685 (to 1e-9). The other 15, all core members,
  differ by at most 0.013, and none changes band. Display and first pass
  agree here only because the published folder equals the trusted voter
  set. Growth into a folder would make them diverge.
- The **final reassessment, which drove placement**, differs from the first
  pass on 548 of 714 scored photos: median 0.0025, maximum 0.030, and
  11 band changes. Ten flip at the 0.55 green edge and one at the 0.30
  yellow edge. No status changed, so here the second pass changed no
  decisions; MW Angels shows the same mechanism losing three cores.
- Of 32 saved `trustedCoreConflict` records shown on the page, 15 carry
  first-pass scores. The other 17 come from an intermediate withdrawal
  round and match neither the first nor the final pass, by up to 0.021.
  The page shows that "saved intake evidence" beside a different live
  score.
- **The applied catalogue contains 0 protected people, 0 protected photos
  and 0 identity anchors.** It keeps 700 run-bound `trustedSourceVote`
  records. All 11 identities are Models. Trusted intake therefore leaves
  nothing durably protected; the next run starts unprotected.
- Even if SIMPLE called `plan_protection`, Models, Prospects and Potentials
  would still not be protected: with the active `groupCastReviewEnabled:
  false`, it marks their evidence "advisory, not a membership lock". Its
  0.55 own-score gate is also stricter than the selected green, yellow or
  orange rule.
