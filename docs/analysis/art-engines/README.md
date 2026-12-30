# Art engine trials

Evidence comparing image engines and templates stage by stage. These are
measurements and visual judgements, not rules. The direction drawn from
them is in [prompt and engine direction](../../design/art-prompt-engines.md)
and the [chain design](../../design/st-chain.md). The stock-template
candidates, and how they were chosen, are in the
[template analysis](../../art/template-analysis-findings.md).

## Method

- **Runs.** The same input keeper goes through each workflow and engine,
  2–3 runs each, queued with ST Batch (`bin\batch-queue.cmd --yes`). Repeat
  runs of one engine and pose can differ by up to 0.1 in face score, so
  judge the best of several runs, never a single image.
- **Face score.** The cosine similarity of SFace embeddings between the
  output and the traced source photo, using YuNet detection and the most
  confident face (not the largest; a false second face scored −0.10). It
  rejects failures but does not rank good edits on its own: an edit that
  barely changed the photo scores highest.
- **Visual sheets.** Contact sheets grouped by input, engine and workflow,
  judged by eye for likeness, pose, outfit, setting and palette.
- **Timings.** ST Jobs timings within one ComfyUI session, or the gaps
  between output files in a sequential queue across sessions (ComfyUI
  forgets its history on restart).
- **Records.** Scripts and sheets are disposable scratch (`tmp\chain\`).
  Each report records the batch IDs and the results.

## Best known engine per stage

| Stage | Best so far | Notes |
| --- | --- | --- |
| `0_Edit` background | Qwen21 | Ideogram barely edited; FireRed changes hair |
| `1_Alpha` Prime and Bare | Qwen21 | Keeps the hairstyle; plain Qwen lets the bun down |
| `1_Alpha` three-quarter | Qwen21, after the TurnB wording | Before the change, only plain Qwen turned |
| `4_Wardrobe` Raven | Qwen | The Stance workflow redraws a fixed pose |
| `5_Scenes` hero scene | Qwen21 or FireRed | FireRed keeps the armour best but can stay in the studio |
| Staged effects pass | Qwen staged scene on a scene keeper | Needs a scene as input |

## Timings (Harbor, RTX 5080, Sovereign Test)

| Engine | Median per image | Middle half | Source |
| --- | --- | --- | --- |
| Qwen (turbo, 4 steps, about 1 MP) | 12–14 s | 9–18 s | Output gaps, December 28–29 (550 jobs) |
| Ideogram | 17–18 s | 16–21 s | Output gaps (519 jobs) |
| SenseNova | 33–35 s | 32–41 s | Output gaps (208 jobs) |
| Qwen21 (25 steps, at input size 1248x1664) | 36–37 s | 29–47 s | Output gaps (1,059 jobs); ST Jobs 48 s for Prime (December 30, 4 jobs) |
| FireRed | 39–42 s | 37–44 s | Output gaps (389 jobs) |

- Output gaps include model switching when engines alternate, so the
  times are estimates.
- Qwen21's time grows with the input size because it does not resize.
- Earlier ST Jobs readings (December 28, Angelica): Qwen21 33–37 s per job,
  and 47–56 s for the more detailed "Seated" workflows.

## Reports

| Date | Report | Scope |
| --- | --- | --- |
| December 24–29, 2026 | [`0_Edit` engines](2026-12-28-0-edit-engines.md) | Whole Female `0_Edit` series on Qwen, Qwen21, FireRed, Ideogram and SenseNova (`background` on all five; other groups on Qwen21); engine roles |
| December 29–30, 2026 | [Drakness chain](2026-12-29-drakness-chain.md) | First staged chain (`0_Edit` → `1_Alpha` → `4_Wardrobe` → `5_Scenes` → staged pass); Fire Dragon engine comparison; three-quarter wording |
