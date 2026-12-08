# Likeness runs

Evidence from likeness runs: what each run did, what it measured, and how
it compares with earlier runs on the same inputs.

- The [current state](../../design/likeness-processing.md) describes the
  flow and lists the areas of concern. It links here for evidence instead of
  holding run detail.
- The [future state](../../design/likeness-processing-future-state.md) and
  the [processing contract](../../art/likeness-processing-contract.md) own
  the target and the rules. A run never changes a rule by itself.
- What a run teaches and the work it leads to go in the
  [priority-reset plan](../../plans/2026-11-05-priority-reset.md).

Write one document per run, or per comparison, named
`YYYY-MM-DD-<short-name>.md`. Record the Universe or root, input, code
revision, command, receipts and phase times. Keep measurements separate
from interpretation, and say what was not measured.

| Run | Input | Code | Outcome |
| --- | --- | --- | --- |
| [Timing baseline, Dec 4](2026-12-04-timing-most-wanted.md) | `B:\Most Wanted`, 248 photos | `779820d98` | Passed; 758 s preview, 510 s apply |
| [Universe series, Dec 4-6](2026-12-05-universe-series.md) | Angels, Sisters, MW Angels, MW Sisters | `51e69dd21` | Three passed; MW Angels blocked; MW Sisters stopped |
| [MW Angels, Dec 5: blocked baseline](2026-12-05-mw-angels-blocked.md) | MW Angels, 910 photos | `51e69dd21` | Publication blocked by 3 lost cores |
| [MW Angels, Dec 6: trusted auto-protection](2026-12-06-mw-angels-auto-protection.md) | Same as Dec 5 | Slice 1 (uncommitted) | Passed through apply and checks; 0 lost cores; all 850 protected photos in their home Gallery |
| [MW Clean, Dec 7: admission timers](2026-12-07-mw-clean-timers.md) | MW Clean, 246 photos | `ddca3d5b4` | Preview passed in 603 s; admission took 7 s, so the slow case did not reproduce |
| [MW Duvals, Dec 7: slow admission gone](2026-12-07-mw-duvals-timers.md) | MW Duvals, 380 photos | `ddca3d5b4` | Preview passed in 695 s; admission took 17 s, down from 976 s on Dec 5; not blocked |
| [MW Angels, Dec 7: single assessment confirmed](2026-12-07-mw-angels-confirmation.md) | Same as Dec 5 | `b767ecffd` | Preview 1,332 s, apply 1,666 s (Dec 6: 19,718 s and 20,204 s); admission 105 s; 0 lost cores; checks pass at `b767ecffd` |
| [MW Angels, Dec 7: publication sub-step timings](2026-12-07-mw-angels-publication-timers.md) | Same 910-photo input | `1ff817912` + local timing patch | SIMPLE `normal-rebase` / LEAN profile; apply 1,708 s, publication 1,379 s; product/workflow staging 974 s |
| [MW Angels, Dec 7: first pass final (C2)](2026-12-07-mw-angels-c2.md) | Same 910-photo input | `fc108470d` | Preview 1,617 s, apply 1,692 s; admission 2.6 s (was 111.9 s); 0 lost cores; one placement changed (rival kept); checks pass |
| [MW Angels, Dec 8: trusted rivals wait in Review](2026-12-08-mw-angels-rival-review.md) | Same 910-photo input | `b22c76ed9` | Same assessment as C2; exactly the 12 rivals moved from the rival's Gallery to its Review; checks pass |
| [Most Wanted, Dec 8: L1 baseline](2026-12-08-mw-baseline.md) | `Most Wanted 2026-12-08`, 243 photos | `941a59183` | Preview 490 s, apply 381 s; 202 protected in-run but 0 in the catalogue; Katia formed no identity and one photo reached Lora Cross's Gallery; 11 empty source folders |
