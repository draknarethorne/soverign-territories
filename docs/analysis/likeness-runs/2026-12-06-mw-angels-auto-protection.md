# MW Angels, Dec 6: trusted auto-protection

| Field | Value |
| --- | --- |
| Universe | `mw-angels-20261206-01` (new, empty) |
| Input | Same as the [Dec 5 baseline](2026-12-05-mw-angels-blocked.md): `B:\Most Wanted Backups\Most Wanted 2026-12-05 Angels`, 910 photos in 20 folders |
| Code | `51e69dd21` plus the uncommitted slice-1 trusted auto-protection |
| Command | The Dec 5 series chain: fresh LEAN `normal-rebase` preview, then apply with `--sandbox-apply-draft`, the installed check and the Gallery check |
| Logs | Universe `preview-console.log` and `apply-console.log`; chain log in ignored `tmp\likeness-runs-20261206\chain.log` |
| Status | Preview, apply, installed check and Gallery check all exited 0 |

## What changed in the code

Slice 1, described in the
[current state](../../design/likeness-processing.md#trusted-auto-protection-slice-1):
a trusted named-folder photo that scores green, yellow or orange against
its own folder in the first pass is protected and votes. Later rounds
never release it; their scores are kept as evidence only. The
reassessment loop itself is unchanged.

## Preview compared with the baseline

| Measure | Dec 5 baseline | Dec 6 | Source |
| --- | ---: | ---: | --- |
| Preview wall time (s) | 10,975 | 19,718 | Chain logs |
| Preparation (s) | 1,005 | 956 | `phaseLog` |
| `fresh-source-measurement`, which includes the first trusted assessment (s) | 1,309 | 264 | `phaseLog` |
| First-assessment calls (last printed counter) | 11,000 | 1,800 | Console |
| `bounded-two-round-admission` (s) | 8,646 | 18,485 | `phaseLog` |
| What ran inside that admission timer | Admission and the deep joint diagnostic; the post-settle reassessment did not run because the plan was blocked | Admission and the post-settle reassessment of all 907 photos; no diagnostic, because the plan was not blocked | Receipt fields |
| Settle: moved / released / flagged | 0 / 0 / 108 | 0 / 0 / 87 | `phaseLog` |
| Initially supported core voters (`initialTrustedCoreContinuity`) | 779 | 850, all protected | Receipt |
| Lost cores | 3 | 0 | Receipt |
| Released to a rival | 20 | 0 | Receipt |
| Conflicts in continuity | 30 | 112 | Receipt |
| Protected photos that later failed and were kept: first assessment / post-settle | — | 159 / 138 | Rows carrying `intakeCoreProtectionReassessment` |
| Final statuses: supported / hold / rival | 756 / 3 lost holds / 20 released (of 779 voters) | 850 / 45 / 12 (all 907) | `trustedFinalSourceAssessment` |
| Publication blocked | yes | no; 0 blockers of any kind | Receipt |

Receipt: `_reports\runs\normal-rebase-mw-angels-20261206-01-preview.json`.

## Observations

- **Protection held through the preview.** No protected photo was lost or
  released, and the publication block did not fire. The block itself is
  unchanged.
- **The first assessment shrank about six-fold** (about 11,000 to 1,800
  calls; 1,309 s to 264 s), because protected photos are no longer
  withdrawn and so fewer rounds follow. Later rounds still re-score
  protected photos: 159 failed a later round and were kept
  ([C1](../../design/likeness-processing.md#areas-of-concern)).
- **The admission timer doubled for a different reason.** Because the plan
  was no longer blocked, the post-settle trusted reassessment ran and
  re-scored all 907 photos against settled cores
  ([C2](../../design/likeness-processing.md#areas-of-concern)). Settle had
  moved nothing, so the pass had nothing new to check. It also changed a
  final status: 11 rivals in the first assessment, 12 after it. Admission
  has no sub-timers, so the share of the 18,485 s spent in this pass is
  not measured ([C11](../../design/likeness-processing.md#areas-of-concern)).
- **Conflicts rose from 30 to 112** in continuity, and the post-settle pass
  records 174. These are protected photos with a close or higher rival,
  kept as evidence. The rise is expected because close-rival photos are
  no longer released. Their scores come from different rounds, not one
  reference set ([C7](../../design/likeness-processing.md#areas-of-concern)).
- The apply recomputes the plan, including admission, instead of reusing
  the preview ([C10](../../design/likeness-processing.md#areas-of-concern)).
  It printed nothing for about five hours.

## Apply and checks

| Step | Exit | Wall (s) |
| --- | ---: | ---: |
| Apply (`--sandbox-apply-draft`) | 0 | 20,204 |
| Installed check | 0 | 9 |
| Gallery check | 0 | 91 |

Applied receipt: `_reports\runs\normal-rebase-mw-angels-20261206-01.json`.
Apply phases: preparation 8 s (reused), measurement 266 s, admission
18,689 s (recomputed, [C10](../../design/likeness-processing.md#areas-of-concern)),
publication 1,227 s.

- **Protection held through apply.** All 850 protected photos moved to
  their own identity's Gallery; none went to Review or another identity.
  0 lost cores.
- **Placement of all 910 photos:** 851 kept in their home Gallery, 41 in
  their identity's Review ("requires identity review"), 18 to another
  identity. 12 of the 18 are clear-rival matches of unprotected photos; 3
  are Katia Duvanti's photos, which cannot form an identity.
- **174 protected photos carry rival-conflict evidence**, most in Petra
  Cole (32), Zara Lane (23), Angelica Vale (19), Adrianna Cruz (16) and
  Amara Cross (14). This is the list the protected-import rival audit
  would show.
- **Nothing is durable:** the catalogue has 0 protected people
  ([C6](../../design/likeness-processing.md#areas-of-concern)).
- End to end: about 11 hours, against the baseline's 3 hours to a blocked
  preview.

Viewer: `_reports\library\people_gallery_review.html` under the Universe's
Working folder.
