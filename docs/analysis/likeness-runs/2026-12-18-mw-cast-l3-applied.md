# Dec 18 combined cast L3 applied run

## Setup and receipt

Harbor, reset-only Universe `mw-cast-l3-20261217-01`, created from
`B:\Sovereign Territories Intake\Combined 2026-12-10`. The exact reviewed
preview was applied after approval; this was not a new preview or a rerun.
No Production or source-intake changes were made. The apply removed 58 empty
named-source folders inside the Universe, with no source-photo pruning and
no emptied identity folders retired.

The run used LEAN, `females-v1`, the machine defaults of four preparation
workers and eight threads. Branch `work/sandbox-rebase-acceptance` was at
`85fd094a82` with the existing worktree changes. The applied receipt binds
implementation SHA-256
`b76a2ef611ce28b6235bcf960f1a82666c7233d6a5cdc0180ec7e1c1785f0122`,
policy SHA-256
`0e8be827eee8d9a982181f11afd7bb19b3bc10783871e042446ae2b4a1be672c`,
and configuration SHA-256
`f377d7321334c8e3cd28128cd996416fea030e31afd644f54165de20f178529d`.
The receipt status is `applied`, created `2026-12-18T15:35:16Z`; the
separate installed `normal-rebase --check` passed.

Receipt:
`B:\Sovereign Territories Universes\mw-cast-l3-20261217-01\_reports\runs\normal-rebase-mw-cast-l3-20261217-01-01.json`.
The apply console log is retained at `tmp\mw-cast-l3-apply.log`.

## Result

- 1,964 physical source rows produced 1,964 distinct destinations; no
  duplicate archives or junk dispositions. The source remained unchanged.
- The run bound 21 cast markers (11 Angels and 10 Sisters). The resulting
  People overview reported 29 identities: 10 Sisters, 11 Angels, 7 Models
  and 1 Prospect.
- The final audit completed one pass with 113 report-only flags. It recorded
  1,841 protected photo IDs, zero lost photos and zero core diagnostics.
- One green-rival move was recorded: Angelica Vale to Models/Fia Hadley.
  Three Katia Duvanti photos were held in `Various/Katia Duvanti/gallery`;
  only two met the three-usable-photo formation minimum, so no placement was
  made for them.
- `normal-rebase --check` passed after publication.

## Timing and live output

The approved preview took 1,999.1 s (preparation 1,830.0 s; measurement
141.8 s). The applied receipt's phase log totals approximately 2,326.5 s
across its measured phases; this is not end-to-end wall time and excludes
receipt and recap generation. The `final-rival-viewer-publication` phase
took 2,094.2 s, including:

| Step | Seconds |
| --- | ---: |
| Product and workflow staging | 1,168.9 |
| Filesystem publication and folder retirement | 396.4 |
| Viewer finalization and report binding | 460.0 |
| Final verification and journal completion | 28.8 |

The first two steps took 1,565.3 s (about 26 minutes) without live progress
output. Output resumed during viewer finalization, with progress every
1,024 of 17,968 files read/sealed. The run completed; the quiet interval is
not evidence that it stalled. After this run, a bounded, output-only change
was authorized and implemented on the SIMPLE rebase apply path. Product,
workflow-selection, previous-native history, derivative-retirement and
transaction loops now emit flushed phase/count output at phase boundaries
and completion, with throttled updates during active item loops. The focused
fixture regression ran 220 tests in 146.708 s:

```text
.\.venv-processing\Scripts\python.exe -m unittest tools.art.likeness_library.tests.test_normal_rebase tools.art.likeness_library.tests.test_normal_import
```

Targeted markdownlint passed for this report and the
[open-topics plan](../../plans/2026-12-11-likeness-open-topics.md). The
logging change has not been exercised in a new Universe run; the existing
receipt and installed check remain unchanged.
This evidence is recorded under LT6 in the
[likeness open-topics plan](../../plans/2026-12-11-likeness-open-topics.md#tooling).

## Browser and report evidence

The applied recap and placement audit opened in the browser. The audit
reported 1,961 of 1,964 distinct destinations matched to the saved Review
snapshot by path and recorded native hash. Its expanded unavailable/stale
section lists three Katia Duvanti photos. The files remain in
`Various/Katia Duvanti/gallery`, but are absent from the Review snapshot;
this is an evidence/UI inventory gap, not evidence that the files were lost.
The Review page is not a complete census of every identity domain, and
snapshot matching does not freshly hash the image bytes.

Read-only browser sampling found:

- The Overview showed 29 people and 1,902 Gallery photos; 30 visible
  thumbnails loaded.
- The Review queue showed 59 of 59 photos in `Various`; the sampled items
  loaded. Freya Hadley's six Gallery photos also loaded.
- A `Review identity` audit link opened the Angels/Sammara Gallery filter,
  showing 115 photos. Six initially loaded images had zero failures, and no
  staged actions were present. This was a representative check, not an
  exhaustive image/link audit or human identity/crop acceptance.
- The audit snapshot showed nine of 1,961 report images loaded at inspection
  time, with zero failures among those loaded. Its current-file links are
  explicitly not fresh byte certification.

The apply log also contains 532 diagnostics stating that existing report
assets differed from regenerated bytes and were not certified for omission
from future backups (12 concern Freya's head/chest variants). A later
read-only trace showed these are an ordering artifact, not missing or corrupt
assets: viewer finalization builds Overview before Review writes the shared
content-keyed JPEGs, and the report-asset check uses the same wording for a
not-yet-written target as for differing bytes. All 532 files (266 head and
266 chest, 14,139,937 bytes) now exist, are referenced by Review, match the
final manifest SHA-256 values and match the images embedded in Overview HTML.
Separately, Overview Markdown wrote 258 fallback JPEGs (7,228,856 bytes) that
are byte duplicates of cached chest thumbnails; they remain referenced and
must not be deleted while Markdown links them.

## Step-back

The exact-preview apply and installed check passed. On 2026-12-18 the user
accepted the Sister and Angel assignments and image moves. L3 is not closed:
the held Katia evidence/UI gap remains, and report duplication plus avoidable
file copying are prioritized before L4 daily intake.
Do not infer identity from scores or from the successful check. No Universe
rerun/reset, Production change, source pruning, commit or push occurred in
this step-back.
