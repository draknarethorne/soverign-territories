# `0_Edit` engine comparison (December 24–29, 2026)

The first comparison of the candidate engines against plain Qwen, on
Harbor in the Sovereign Test workspace. It used the whole Female `0_Edit`
series, as the user chose instead of a small sample (NT4, December 24),
because that series exercises most of what each engine needs to do. The
method is in the [engine trials README](README.md). The candidates and how
they were chosen are in the
[template analysis](../../art/template-analysis-findings.md).

## Setup

- **Engines.** Plain Qwen (2511, turbo) as the baseline, with FireRed and
  three candidates: Qwen21 (Qwen Image 2.1), Ideogram 4.6 and SenseNova
  U1.6. Each candidate's `ST2_*` template reuses the prompt from the Qwen
  version of the same workflow (NT3).
- **Workflows.** The Female `0_Edit` series, 45 workflows per candidate:
  135 candidate workflows, deployed only to Sovereign Test (NT5).
  `0_Edit` is the only stage that pre-generates every engine. FireRed is
  included so prompts can be hand-tuned there (December 29, user).
- **Inputs.** Models, Angels and Sisters photos from the 1248x1664
  Sovereign Test image libraries, queued by folder with ST Batch.
- **Size.** At 1248x1664 Qwen21's `0_Edit` output is much better than at
  944x1104 (user, December 24). Qwen21 renders at the input's own size.
  Plain Qwen 2511 snaps to about 1 MP (a 1248x1664 input comes out at
  880x1184). The size decision is NT7 in the
  [plan](../../plans/_archive/completed/2026-12-22-art-candidate-templates.md).

## Renders on disk

Counted on December 29 from `ComfyUI-Outputs\Sovereign Test`; all date
from December 28–29. Not counted: 630 Qwen21 background renders from the
December 27 batches, which the filename-node and wrong-tab bugs broke.
They were deleted before the rerun.

| `0_Edit` group | Qwen | Qwen21 | FireRed | Ideogram | SenseNova |
| --- | ---: | ---: | ---: | ---: | ---: |
| `background` | 454 | 413 | 292 | 470 | 164 |
| `cleanup`, `enhance`, `full`, `pose` | - | 105 each | - | - | - |
| `deluxe` | - | 135 | - | - | - |

Only `background` ran on every engine; the other groups were run on
Qwen21 alone.

## Results

These are the user's visual judgements across the series (December 28–29),
not measured scores. The measured check is stage 1 of the
[Drakness chain](2026-12-29-drakness-chain.md).

| Engine | `0_Edit` result | Role it suggests |
| --- | --- | --- |
| Qwen21 | Most consistent at keeping the original likeness and pose while removing the background or adapting clothing, though not always | Target engine for the lower stages |
| Qwen | Fast and generally reliable, more cartoon-like and well below Qwen21 | Baseline for comparing every engine and for quick prompt tests |
| FireRed | The user's next favourite for backgrounds, but often changes hair and misses parts of a prompt that asks too much | Background work with short prompts |
| Ideogram | Fast; odd and inconsistent camera angles, though suited to some more realistic poses | Not a default |
| SenseNova | Poor at these lower-stage edits | An effects pass on finished scenes |

Seen on every engine:

- Background removal or expansion happens on some runs and not others,
  and runs of one workflow vary. Judge an engine and pick keepers from the
  best of several runs.
- Hands sometimes go missing or end up behind the back, probably from
  the "remove objects from hands" wording, which some Sisters and Angels
  photos need.

## Measured check: Drakness stage 1

Stage 1 of the [Drakness chain](2026-12-29-drakness-chain.md) re-ran
`background` and `Background Plus` on all five engines for two Drakness
photos and scored them by face similarity:

- Qwen21 gave the cleanest background removal while keeping the person,
  and its keepers fed the rest of the chain.
- Ideogram barely edited the photo, so it scored highest. This showed the
  face score is a failure filter, not a picker.
- Face scores ranged from 0.50 to 1.00.

## Timings

Per-image times come from the gaps between output files on December 28–29
and are in the [engine trials README](README.md#timings-harbor-rtx-5080-sovereign-test).
This series supplied most of those samples. ComfyUI forgets its job
history on restart, so no per-job timings remain for these runs.

## Conclusions and what is open

- Qwen21 is the `0_Edit` engine to build on; plain Qwen stays the fast
  baseline (December 25 working direction, NT6).
- Each engine's prompt has to suit what that engine reads. Qwen21 follows
  cues that plain Qwen ignored, so trim prompts written for Qwen. The
  direction is in [prompt and engine direction](../../design/art-prompt-engines.md).
- Not yet measured: the NT5 per-engine VRAM and identity scores across
  the whole series, same-seed size comparisons (NT7), and turbo against
  full-quality runs, including plain Qwen without turbo (parked).
- NT6, adopting or archiving each candidate, is still the user's
  decision.
