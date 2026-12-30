# Most Wanted, Dec 9: rival rule A15/B2 verified

Verification run for the Dec 9 trusted rival rule (A15 move, B2 flag,
otherwise the Dec 7 rival Review) in the
[processing contract](../../art/likeness-processing-contract.md).

| Item | Value |
| --- | --- |
| Universe | `mw-20261209-01` (fresh, no earlier metadata) |
| Input | `B:\Sovereign Territories Intake\Most Wanted 2026-12-08`, 243 photos, 11 named folders |
| Code | `0a9292e42` (clean worktree for runtime code) |
| Command | `tmp\run-intake.ps1 -Id mw-20261209-01 -Workers 2`: universe, `normal-rebase` preview, apply, check, gallery check |
| Receipts | `_reports\runs\normal-rebase-mw-20261209-01-preview.json` (`3c46077c…`), `normal-rebase-mw-20261209-01.json` (`0cbf024e…`), `.likeness-library.json` (`f69404f2…`) |
| Result | Every step exit 0; not blocked; no warnings; 22 empty source folders removed |

Paths are under
`B:\Sovereign Territories Universes\mw-20261209-01\Sovereign Territories Sandbox\Working`.

## Measurements

| Step | Seconds |
| --- | --- |
| Preview | 591 (profile preparation 557, fresh measurement 23, assessment references 7) |
| Apply | 372 (publication 336: product and workflow staging 223, viewer finalization 88, filesystem publication 16) |
| Check / gallery check | 3 / 30 |
| Size | 4.79 GB |

Admission took under a second in both preview and apply.

## Placement

Trusted assessment of 240 photos: 200 supported, 26 held, 11 rival,
3 moved. The catalogue has 243 photos, 10 people and 203 protected photos.
The audit raised 77 flags (73 orange, 4 red; 21 Petra Cole, 19 Angelica
Vale, 12 Zara Lane).

Held: 13 did not qualify for their own identity, 9 carry the B2 flag
(below), and 4 lack single-face quality.

**A15 moves** (green rival leading by 0.15 or more; now voting and protected
in the rival's Gallery):

| Photo | From | To | Own / rival |
| --- | --- | --- | --- |
| `image_7508203103702313943` | Zara Lane | Amara Cross | 0.36 / 0.56 |
| `image_7513772877503263449` | Amara Cross | Zara Lane | 0.40 / 0.58 |
| `image_7519426895425319313` | Angelica Vale | Fia Hadley | -0.18 / 0.62 |

The first two swap one photo each way between Zara Lane and Amara Cross.
Both clear the rule; check them as possible source mix-ups.

**B2 flags** (rival two or more bands higher but no move; the photo stays
in its home Gallery, nonvoting, labelled "Rival conflict"):

| Photo | Home | Rival | Own / rival |
| --- | --- | --- | --- |
| `image_7513772522136414937` | Jacinta Alden | Fia Hadley | -0.03 / 0.22 |
| `image_7518039941967282403` | Fia Hadley | Petra Cole | -0.08 / 0.18 |
| `image_7518040212685416625` | Petra Cole | Amara Cross | 0.02 / 0.21 |
| `image_7518041771856669330` | Petra Cole | Fia Hadley | -0.03 / 0.18 |
| `image_7518042092123535238` | Petra Cole | Zara Lane | 0.02 / 0.22 |
| `image_7519427243710974696` | Petra Cole | Freya Hadley | -0.11 / 0.29 |
| `shot_20261019152354` | Petra Cole | Jacinta Alden | 0.02 / 0.31 |
| `shot_20261019152359` | Petra Cole | Frita Hadley | 0.15 / 0.33 |
| `image_7523112052269094108` | Lora Cross | Amara Cross | 0.13 / 0.34 |

Seven are purple at home and two red. Six are Petra Cole photos pointing
at five different rivals, which suggests weak Petra photos rather than a
single mix-up.

**Rival Review** (other decisive rivals; nonvoting in the rival's Review):
11 photos, 4 of them to Freya Hadley.

**Unformed:** Katia Duvanti (2 usable photos) formed no identity. One
photo reached Lora Cross's Gallery, one Fia Hadley's Review.

## GUI

- Overview: `_reports\library\gallery.html` shows 9 "Rival conflict" labels.
- People Gallery and Review: `_reports\library\people_gallery.html`,
  `_reports\library\people_gallery_review.html`.
- Run recap and audit: `_reports\rebase-recap\applied\mw-20261209-01.html`,
  `mw-20261209-01-audit.html`.

## Not measured

The Review page was not opened in a browser for this run; its data carries
the flags. Placement was not compared photo-by-photo with
`mw-20261208-02`, which ran under the earlier rival rule.
