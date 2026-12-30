# Template analysis: stock ComfyUI edit templates (Dec 22, 2026)

**Status:** Dated candidate analysis, not a decision or an operational reference.
**Machine:** Harbor, RTX 5080 (16 GB VRAM); about 1.5 TB free on `B:`.
**Current masters:** the STx templates in [`workflows/README.md`](../../workflows/README.md#stage-templates).

This analysis replaces the September 2026 version, which was written for an
8 GB RTX 3050. That version, including its disk-cleanup proposal, remains in
git history. Nothing here selects a new model or changes the generator. A
template becomes part of the suite only after a test on this machine, the
user's choice and a new STx master built from it.

The stock templates live in the base ComfyUI workspace:
`B:\Comfy-Desktop\ComfyUI-Installs\ComfyUI\ComfyUI\user\default\workflows\_templates`.
Models are shared from `B:\Comfy-Desktop\ComfyUI-Shared\models`. The top
level holds the templates our STx masters came from and the candidates still
worth testing. `_archive\` holds those we know we do not need to test.

**Measured results (added December 30):** the candidates tested on Harbor
became the `ST2_Qwen21`, `ST2_Ideogram` and `ST2_SenseNova` templates. Their
stage-by-stage results, timings and the scoring method are in the
[engine trials](../analysis/art-engines/README.md). Further templates to
test are added there as new dated reports.

## 1. Templates our STx masters are based on (keep)

| Stock template | STx master | Model | Fast mode |
| --- | --- | --- | --- |
| `image_qwen_image_edit_2511` | ST0 Text, ST1 A Pose, ST2 Edit | Qwen Image Edit 2511 fp8mixed | Lightning LoRA, 4 steps |
| `image_qwen_image_edit_2511_int8` | ST4 Qwen Polish | Qwen Image Edit 2511 int8 | Lightning LoRA, 4 steps |
| `image_firered_image_edit1_1` | ST3 FireRed Final | FireRed Image Edit 1.1 | Lightning LoRA, 8 steps (switch in the template) |
| `video_minimax_h3_i2v` | ST6 Reel and Match | MiniMax H3 first/last frame to video | turbo LoRA, 8 steps |

The Flux 2 templates (ST3 Flux Final, ST4 Flux Polish) are being removed
from the suite by Beacon. Their stock sources were already in `_archive`.

## 2. Candidates to test

All sizes were read from the Hugging Face download headers on Dec 22. "On
disk" means already in the shared models folder.

| Priority | Template | Model | Still to download | Fast mode | Why test it |
| --- | --- | --- | --- | --- | --- |
| 1 | `image_ideogram_4.6_dev_image_edit` | Ideogram 4.6 dev (9.3B, int8) | **nothing** | 12-step scheduler; magic-prompt LoRA; "snapback" keeps unedited areas | Built for repeatable precise edits. Highest score on the vendor's face-consistency-over-five-edits benchmark (see section 5). **License limits** (section 5). |
| 2 | `image_qwen_image_2_1_image_edit` | Qwen Image 2.1 (int8) | 7.9 GB | 25 steps; no LoRA yet | Successor to 2511: native 2K, several reference images, transparent output. Third among open-weight models on the independent editing leaderboard. |
| 2b | `image_qwen_image_2_1_turbo_image_edit` | Qwen Image 2.1 Turbo (int8) + Qwen 3.5 9B prompt enhancer | 17.4 GB (shares 0.7 GB VAE with 2.1) | **8-step turbo schedule**; prompt rewrite can be switched off | Turbo version of the above; test after the standard one. |
| 3 | `image_sensenova_u1.6_image_edit` | SenseNova U1.6 (8B, int8) | 27.1 GB (8-step LoRA already on disk; the 9.5 GB prompt enhancer is shared with Qwen 2.1 Turbo) | **"Turbo Mode?" switch**, 8 steps | Aimed at portraits and aesthetics; checks its own output. |
| 4 | `image_qwen_image_edit_2511_systms_action` | Qwen 2511 bf16 + `QWEN_EDIT_ACTION_V1` LoRA | the action LoRA (small); the template expects 2511 bf16, so point it at our fp8mixed | Lightning LoRA, 4 steps | Same model as ST2 with an action LoRA; could help motion and stance edits. |
| 5 | `image_longcat_image_edit` | LongCat Image Edit (bf16) | 12.5 GB | none; 50 steps recommended | Shares our Qwen 2.5 VL text encoder. Slow. |
| 6 | `image_mage_flow_edit_turbo_int8` | Microsoft Mage-Flow Edit Turbo (4B) | 13.4 GB | **turbo, 4 steps** | Small and fast; 1–3 references. Likely a lower quality ceiling. |
| opt | `image_flux3_klein_image_edit` | FLUX 3 Image Klein base (int8) + prompt upsampler | unknown: the repository is gated (HTTP 401) | none; 50 steps, CFG 3.5 | Different look from the Qwen family. Needs a Hugging Face login and acceptance of the licence. |
| video | `video_minimax_h3_r2v` | MiniMax H3 reference to video | **nothing** | turbo LoRA, 4 steps (v0.1) | Several reference images (identity, outfit, motion) into one clip; the multi-image phase in [the H3 video notes](minimax-h3-video-templates.md#the-rv2-and-the-multi-image-phase). |

The stock `video_minimax_h3_i2v` needs a 2.8 GB int8 video VAE to run
unchanged. ST6 does not, because it keeps the fp16 VAE.

Turbo or few-step options are available for Qwen 2.1 Turbo, SenseNova,
Mage-Flow, the action template, the H3 video templates and, partly,
Ideogram. These are the best fit for the STx pattern of a turbo switch with
a slower quality run.

## 3. Archived on Dec 22 (no test planned)

| Template | Reason |
| --- | --- |
| `image_minimax_h3_image_edit` | 56.6 GB to download; works at about 16 MP with a 27 GB text encoder, too heavy for 16 GB. It leads the open-weight editing leaderboard, but ranks 26th of 27 for keeping a face consistent. |
| `image_p_h3_image_edit` | Same H3 family; 16.9 GB on top of the 21 GB H3 base. |
| `image_chrono_edit_14B` | 41.4 GB, Wan-based; aimed at physical and time-based edits, not identity. |
| `image_omnigen2_image_edit` | Older (2025) multi-reference model; superseded by Qwen 2.1 and Ideogram. |
| `image_sd3.5_large_blur` | Text to image with a blur ControlNet, not an identity edit. |
| `image_qwen_image_edit`, `image_qwen_image_edit_2509` | Superseded by 2511, which our masters use. |
| `image_qwen_edit_2511_lora_inflation` | Novelty "inflate" LoRA. |
| `image_simple3StepImage_v10` | Generic demo with no model selected. |

Already in `_archive` before Dec 22: the Flux 2 and Flux Kontext templates and
`image_wan2.1_fun_control`.

## 4. Test plan for the next Harbor handoff

The ordered tasks, the user's December 22 decisions (candidates, sampling,
deployment scope) and Harbor's findings are in the
[candidate templates plan](../plans/_archive/completed/2026-12-22-art-candidate-templates.md)
(NT1–NT6). The steps below are the measurement method it follows.

Harbor is faster than the other machine, so candidate tests run here.

1. Wait until Beacon's latest STx templates and filename-naming nodes are
   deployed on Harbor (his pending workspace handoff).
2. Use 2–3 identities with trusted reference images, and a fixed set of edit
   prompts covering an A-pose, an outfit change and a scene. Run each prompt
   with the same seed through ST2 (Qwen 2511), ST3 (FireRed) and each
   candidate, in priority order. Write only to a test output folder, never to
   a shared art workspace.
3. Record seconds per image, peak VRAM, and the identity score from the
   likeness tooling (the exact command is chosen in the handoff). Put the
   images side by side for the user's visual judgement.
4. Download a model only when its test is next; disk space is not the limit.
5. For each candidate the user likes, build an STx wrapper in the same
   style as the existing masters. Put sampling in a subgraph, expose a turbo
   switch, add the standard size node and the filename-naming nodes, and keep
   the raw stock template as its reference.

## 5. External evidence (read Dec 22, 2026)

| Source | What it says | Caveat |
| --- | --- | --- |
| [Artificial Analysis image editing leaderboard](https://artificialanalysis.ai/image/leaderboard/editing) | Open-weight leaders: H3 Image 1130, Fibo 2.0 1088, Qwen-Image-2.1 1084 Elo. | General editing, judged by preference, not identity. |
| [Ideogram benchmarks](https://ideogram.ai/benchmarks/) | Face kept through five edits: Ideogram 4.6 1,818 ±27 (84.8% win rate); MiniMax H3 Image 198 ±27 (26th of 27). Ideogram 4.6 High scores 4.21/5 on character consistency, ahead of GPT Image 2.6 at 4.14. | Run by the vendor. |
| [Ideogram 4.6 repository](https://github.com/ideogram-oss/ideogram4.6) | Weights under the "Ideogram 4.6 Non-Commercial" licence: non-commercial use, or commercial use under US$1M yearly revenue; hosting it as a service needs a separate agreement. The licence also covers generated images. | Decide before using it for published card art. |
| [FireRed versus Qwen 2511](https://firered-image.com/docs/firered-image-edit-vs-qwen-image-edit-2511) | FireRed 1.1 favours portrait consistency and makeup; Qwen 2511 favours multi-person consistency and geometry. | Published by FireRed. |
| [MiniMax H3 review](https://minimax-h3.app/review) | 30 jobs: image to video is the best for one person, reference to video gives the most identity and wardrobe control; peak VRAM about 44 GB. | On a larger GPU; expect offloading and slower runs on 16 GB. |
