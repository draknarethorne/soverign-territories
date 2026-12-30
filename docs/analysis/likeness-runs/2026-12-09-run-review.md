# Likeness run review, Dec 8-9: six Universes

One review across the six latest disposable Universe runs. It answers one
question: is the core of the new flow solid, and which edges need a look?
Each run's own report holds its full measurements. This page compares them
and lists the specific photos to check.

- Source: existing receipts only (`_reports\runs\normal-rebase-<id>.json`,
  `.likeness-library.json`, `tmp\<id>\steps.txt`). Nothing was rerun or
  changed.
- Visual companion:
  [run-review-2026-12-09.html](<file:///C:/Sovereign-Territories/reports/likeness-run-review/run-review-2026-12-09.html>).
  It is generated output in the Git-ignored `reports\` folder. Each card
  shows the photo, its own and rival scores, where it came from and where it
  went, and three core photos of each identity for comparison. A browser
  check found no broken images.
- Not measured: memory, per-phase timing beyond preview and apply, and how
  the pre-fix runs would place photos on a rerun (estimated below).

## Bottom line

**The core is solid.** All six runs finished every step (Universe, preview,
apply, check, Gallery check). None was blocked from publishing. Trusted
photos that supported their folder are protected in their own Gallery
(all of them in five runs; 1,633 of 1,634 in Female). In the large runs,
most holds are face-quality holds.

**What is left is mostly cross-over in the source folders**, not process
defects:

| Pattern | Where | What it looks like |
| --- | --- | --- |
| Two people mixed in one folder | Sisters: Maisie Savannah / Natti Nova; Female: Nova Lane / Coralie Quinn | Many photos from one folder score clearly higher for one other person |
| One folder scattered across many look-alikes | MW: Petra Cole; Female: Aria Laurent | Single photos each scoring higher for a different person |
| Look-alike families | MW: Fia, Freya and Frita Hadley; Angels: Victoria Belzar / Adrianna Cruz | Small rival leads both ways; likely genuine resemblance |
| Too few photos to form an identity | MW: Katia Duvanti; Female: Alex Mira; People: Hunter Toti, Mila Vasari | Their usable photos joined another identity by ordinary matching (the L1 rule) |

**One process caveat:** Most Wanted, Angels and Sisters ran before the Dec 8
red-in-Gallery fix. On a rerun, about 3 Most Wanted and 5 Sisters red
photos would stay in their named Gallery instead of going to Various. The
fix is verified on Duvals. This is an estimate: red, sent to Various, and
leading its best rival by more than 0.01.

No finding needs a decision before the Sisters and Angels rules discussion.
The Maisie Savannah / Natti Nova split feeds directly into it.

## Summary

Times are in seconds. Supported / held / rival count trusted-source
assessments. Audit flags stay in their Gallery; "rival leads" counts flags
where another identity scores higher.

| Run | Photos | Preview / apply | Size | People / protected | Supported / held (quality) / rival | Audit flags (rival leads) | Unformed folders | Red fix | Result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| [Most Wanted](#most-wanted) `mw-20261208-02` | 243 | 657 / 417 | 4.74 GB | 10 / 202 | 202 / 17 (4) / 21 | 78 (26) | Katia Duvanti | No | Passed |
| [Duvals](#duvals) `duvals-20261208-02` | 134 | 148 / 167 | 1.14 GB | 2 / 80 | 80 / 54 (1) / 0 | 34 (0) | - | Yes | Passed |
| [Angels](#angels) `angels-20261208-01` | 742 | 1,129 / 1,264 | 9.30 GB | 11 / 695 | 695 / 41 (36) / 6 | 46 (14) | - | No | Passed |
| [Sisters](#sisters) `sisters-20261208-01` | 1,058 | 1,622 / 2,086 | 10.98 GB | 10 / 969 | 969 / 37 (20) / 52 | 66 (8) | - | No | Passed |
| [Female](#female) `female-20261208-01` | 1,722 | 3,181 / 2,831 | 21.46 GB | 55 / 1,633 | 1,634 / 61 (55) / 25 | 73 (54) | Alex Mira | Yes | Passed |
| [People](#people) `people-20261208-01` | 944 | 1,284 / 1,327 | 11.71 GB | 43 / 865 | 865 / 65 (64) / 2 | 6 (4) | Hunter Toti, Mila Vasari | Yes | Passed |

Throughput is about 1.1-2.7 s per photo for each of preview and apply, and
output is about 8-20 GB per thousand photos. Runs used 2 workers and ran
one at a time.

## Pages

Each Universe root is
`B:\Sovereign Territories Universes\<id>\Sovereign Territories Sandbox\Working`.

| Run | Gallery | Review | Recap | Audit |
| --- | --- | --- | --- | --- |
| Most Wanted | [Gallery](<file:///B:/Sovereign Territories Universes/mw-20261208-02/Sovereign Territories Sandbox/Working/_reports/library/people_gallery.html>) | [Review](<file:///B:/Sovereign Territories Universes/mw-20261208-02/Sovereign Territories Sandbox/Working/_reports/library/people_gallery_review.html>) | [Recap](<file:///B:/Sovereign Territories Universes/mw-20261208-02/Sovereign Territories Sandbox/Working/_reports/library/rebase-recap/applied/mw-20261208-02.html>) | [Audit](<file:///B:/Sovereign Territories Universes/mw-20261208-02/Sovereign Territories Sandbox/Working/_reports/library/rebase-recap/applied/mw-20261208-02-audit.html>) |
| Duvals | [Gallery](<file:///B:/Sovereign Territories Universes/duvals-20261208-02/Sovereign Territories Sandbox/Working/_reports/library/people_gallery.html>) | [Review](<file:///B:/Sovereign Territories Universes/duvals-20261208-02/Sovereign Territories Sandbox/Working/_reports/library/people_gallery_review.html>) | [Recap](<file:///B:/Sovereign Territories Universes/duvals-20261208-02/Sovereign Territories Sandbox/Working/_reports/library/rebase-recap/applied/duvals-20261208-02.html>) | [Audit](<file:///B:/Sovereign Territories Universes/duvals-20261208-02/Sovereign Territories Sandbox/Working/_reports/library/rebase-recap/applied/duvals-20261208-02-audit.html>) |
| Angels | [Gallery](<file:///B:/Sovereign Territories Universes/angels-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/people_gallery.html>) | [Review](<file:///B:/Sovereign Territories Universes/angels-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/people_gallery_review.html>) | [Recap](<file:///B:/Sovereign Territories Universes/angels-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/rebase-recap/applied/angels-20261208-01.html>) | [Audit](<file:///B:/Sovereign Territories Universes/angels-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/rebase-recap/applied/angels-20261208-01-audit.html>) |
| Sisters | [Gallery](<file:///B:/Sovereign Territories Universes/sisters-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/people_gallery.html>) | [Review](<file:///B:/Sovereign Territories Universes/sisters-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/people_gallery_review.html>) | [Recap](<file:///B:/Sovereign Territories Universes/sisters-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/rebase-recap/applied/sisters-20261208-01.html>) | [Audit](<file:///B:/Sovereign Territories Universes/sisters-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/rebase-recap/applied/sisters-20261208-01-audit.html>) |
| Female | [Gallery](<file:///B:/Sovereign Territories Universes/female-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/people_gallery.html>) | [Review](<file:///B:/Sovereign Territories Universes/female-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/people_gallery_review.html>) | [Recap](<file:///B:/Sovereign Territories Universes/female-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/rebase-recap/applied/female-20261208-01.html>) | [Audit](<file:///B:/Sovereign Territories Universes/female-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/rebase-recap/applied/female-20261208-01-audit.html>) |
| People | [Gallery](<file:///B:/Sovereign Territories Universes/people-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/people_gallery.html>) | [Review](<file:///B:/Sovereign Territories Universes/people-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/people_gallery_review.html>) | [Recap](<file:///B:/Sovereign Territories Universes/people-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/rebase-recap/applied/people-20261208-01.html>) | [Audit](<file:///B:/Sovereign Territories Universes/people-20261208-01/Sovereign Territories Sandbox/Working/_reports/library/rebase-recap/applied/people-20261208-01-audit.html>) |

## Most Wanted

Report: [MW L1 single pass](2026-12-08-mw-l1-single-pass.md). Input:
`Most Wanted 2026-12-08` before your later edits.

- **Core:** placement was identical to the L1 baseline. All 202 supported
  photos are protected in their Gallery.
- **Petra Cole is scattered.** 10 of her 21 rivals and 6 of the 17 holds
  come from her folder, each scoring higher for a different person (Jacinta
  Alden x3, Fia, Freya and Frita Hadley, Amara Cross, Angelica Vale, Zara
  Lane). Check her folder first.
- **The Hadley sisters (Fia, Freya, Frita) and Jacinta Alden** trade
  photos both ways. This looks like resemblance, not misfiling.
- **Nadia Lora is a strong rival.** The largest audit leads point to her:
  `lora_cross_image_7519428569915325090.jpg` (Lora Cross 0.128, Nadia 0.383),
  `zara_lane_image_7519428826725619919.jpg` and
  `zara_lane_image_7519427188538316260.jpg`. A Nadia Lora / Zara Lane pair
  also swapped places: `zara_lane_image_7519428807371492374.jpg` and
  `nadia_lora_shot_20261010125220.jpg` (both in Review).
- **Katia Duvanti** formed no identity. One photo joined Lora Cross's
  Gallery (`lora_cross_image_7518040967496760518.jpg`) and one Freya
  Hadley's Review.
- **Pre-fix estimate:** 3 red photos would stay in Gallery on a rerun
  (Petra Cole, Angelica Vale, Zara Lane; in `Various\review`).

## Duvals

Report: [Duvals red Gallery](2026-12-08-duvals-red-gallery.md). This run
verifies the Molly fix.

- **Core:** Molly's 26 and Mauve's 3 red trusted photos are now in their
  named Gallery as non-voting members. No rivals and no cross-placement.
- **Look at:** Molly's 24 purple photos released to `Various\review`
  (own score below 0.05; for example
  `various_image_7500525556700752438.jpg` at 0.017). If many of them are
  clearly Molly, it is a sign her references are narrow (mostly close-ups),
  not a gate problem.

## Angels

Report: [Angels L1 single pass](2026-12-08-angels-l1-single-pass.md).

- **Core:** the cleanest large run. 695 in Gallery, 36 of 41 holds are face
  quality, no audit flag has a rival lead of 0.1 or more.
- **Look at:** Victoria Belzar and Adrianna Cruz (4 flags, rivals both
  ways), and Mauve Duval / Victoria Belzar
  (`victoria_belzar_image_7535114999761182249.jpg` in Victoria's Review).
- **Pre-fix estimate:** no red photo would change.

## Sisters

Report: [Sisters L1 single pass](2026-12-08-sisters-l1-single-pass.md).

- **Core:** sound; 969 in Gallery.
- **Maisie Savannah dominates the edges.** 32 of her photos score as Natti
  Nova, 11 more as other people, and 16 are held or released. Her
  references and Natti Nova's look very alike on the review page. Either
  her folder mixes two people or they are the same person. **This needs
  your call before the Sisters rules discussion.** Examples:
  `natti_nova_image_7500300441410580449.jpg` (Maisie 0.074, Natti 0.263),
  `natti_nova_image_7500603644668790111.jpg`.
- **Seleene Cruz:** 3 photos score as Natti Nova with very low own scores
  (for example `natti_nova_image_7500635025688275505.jpg`, own -0.053).
- **Jade Santos:** `jade_santos_image_7519503202643258147.jpg` stays in
  her Gallery but scores 0.415 for Amelia Morgan (own 0.157).
- **Pre-fix estimate:** 5 red Maisie photos would stay in her Gallery on a
  rerun.

## Female

Report: [Female and People bulk](2026-12-09-female-people-bulk.md).

- **Core:** 1,634 supported photos, 1,633 protected; 55 of 61 holds are
  face quality.
- **Nova Lane looks mixed with Coralie Quinn.** Seven of her Gallery photos
  score at least 0.1 higher for Coralie (up to 0.650, leads up to 0.40),
  and 3 went to Coralie as rivals. Examples: `nova_lane_image_7518707434514177323.jpg` (0.269 vs
  0.650), `nova_lane_image_7518706953180678345.jpg`.
- **Lara Aria / Natalie Mira:** `lara_aria_image_7521600604777672953.jpg`
  scores 0.686 for Natalie (own 0.248), the biggest lead of all runs. Also
  `ela_model_image_7521330201865464622.jpg` scores higher for Lara Aria.
- **Aria Laurent is scattered:** 7 photos went as rivals to 6 different
  people (Sophie Lloyd x2, Victorya Vale, Nazanin Kavari, Amaru Milan,
  Kaitlyn Fostier, Tallia Storm).
- **Sienna Blake:** 5 rival photos to Sophie Lloyd.
- **Tallia Storm** received single photos from Aria Laurent, Scarlette
  Hayes and Victorya Vale in her Review.
- **Alex Mira** formed no identity; her 2 usable photos joined Sofia
  Varela (one Gallery, one Review).

## People

Report: [Female and People bulk](2026-12-09-female-people-bulk.md).

- **Core:** the quietest run. 64 of 65 holds are face quality, 2 rivals,
  6 audit flags.
- **Unformed folders joined other Galleries:** Hunter Toti's 2 usable
  photos are in Trish Christakis's Gallery
  (`trish_christakis_pic_e8ae34ae.jpg`, `trish_christakis_pic_f846204a.jpg`),
  and Mila Vasari's 2 in Anna Luna's
  (`anna_luna_image_7522442973943956223.jpg`,
  `anna_luna_image_7522443118250430179.jpg`). Hunter's other 7 photos were
  face-quality holds. Add photos to those folders or merge them.
- **Small:** `caroline_methany_image_7529973563956551402.jpg` scores higher
  for Bree Olson; `jamie_lynn_tompkins_image_7520153299635367962.jpg` came
  from Gui Busetto.
