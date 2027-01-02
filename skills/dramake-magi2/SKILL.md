---
name: dramake-magi2
description: Route 4–30s 1080p 25fps multi-cut audiovisual scenes, heavy multimodal referencing (up to 20 combined refs on MAGI-2 or 70 refs on MAGI-2.5), and surgical video_edit/video_extend passes to Sand.ai MAGI-2 and MAGI-2.5 without vendor lock-in.
license: MIT
metadata:
  author: Dramake contributors
  version: 1.7.1
  category: video-production
  tags: ai-video, magi-2, magi-2.5, sand-ai, multi-cut, native-audio, video-edit, video-extend, model-routing
---

# Dramake: Sand.ai MAGI-2 & MAGI-2.5 Multi-Cut Audiovisual Routing

Use this skill to route 4–30s native 1080p 25fps audiovisual scenes, prompt-timed multi-cut sequences (`[0-4s] ... [4-10s] ...`), heavy multimodal reference locks, or hosted `video_edit` / `video_extend` passes to **Sand.ai MAGI-2** (482B MoE) and **MAGI-2.5** (hosted flagship) on any user-chosen API, web UI, or MCP surface. Fully self-contained for standalone use.

## MAGI-2 vs. MAGI-2.5 Capability Matrix

| Capability | **MAGI-2** (482B MoE) | **MAGI-2.5** (Hosted Flagship) |
|---|---|---|
| **Official Model ID** | `sand-ai/magi-2/text-to-video` | `sand-ai/magi-2.5/text-to-video` |
| **Duration & Native Output** | `4–30s`, native **1080p 25fps** | `4–30s`, native **1080p 25fps** |
| **Aspect Ratios** | `16:9`, `9:16`, `1:1`, `21:9` | `16:9`, `9:16`, `1:1`, `21:9` |
| **Native Audio** | 44.1kHz stereo native dialogue, Foley & ambience | Single-pass native dialogue, Foley, ambience & directed score |
| **Reference Limits** | Up to **20 combined** refs across image / video / audio | Up to **70 total** refs (`image: 50`, `video: 10`, `audio: 10`) |
| **Supported Modes** | `t2v`, `first_frame`, `first_last_frame`, `r2v` | `t2v`, `first_frame`, `first_last_frame`, `r2v`, **`video_edit`**, **`video_extend`** |
| **Prompt Multi-Cut Timing** | Supported (`[0-4s] ... [4-10s] ...`) | Supported (`[0-4s] ... [4-10s] ...`) |
| **Best Role** | Complex multi-cut 10–30s scenes & 44.1kHz stereo action/dialogue | Heavy multi-reference cast ensembles (>20 refs), long-shot flagship turns & targeted `video_edit`/`video_extend` |

> **Deprecated Model Guard**: OpenAI Sora API (`sora`, `sora-2`, `sora-2-pro`) shut down on `2026-09-24`. Route legacy Sora specs to `magi-2`, `magi-2.5`, `seedance-2.6`, `muse-video-2`, or `veo-3.1`.

## Step 1: Verify Live Runtime Schema First

Confirm exact parameters on your active surface in a non-secret `model-card.yaml` before submitting paid jobs:
- `exact_model_id` (`sand-ai/magi-2/text-to-video` or `sand-ai/magi-2.5/text-to-video`), `checked_at`, `fresh_until` (<= 14 days)
- Active mode availability (`r2v`, `video_edit`, `video_extend`), duration limits (`4–30s`), 25fps timeline alignment, and live account pricing (built-in Dramake rates are user-configurable planning estimates—override with `--rates`)

## Step 2: Time-Interval Multi-Cut Choreography

Take advantage of MAGI-2 / MAGI-2.5 prompt time ranges without overloading one block with unrelated physics chains:
- Write explicit non-overlapping intervals covering `0` to `duration_s`:
  - `[0-4s] Wide concourse shot as Mei slows beside the bench. Sync distant rail hum.`
  - `[4-10s] Cut to tight close-up as she looks back. Mei says "Don't look back until the gate opens."`
- Keep each sub-cut anchored to the same scene, lighting, and axis; reserve `0.5–0.8s` edit handle on the closing interval.
- On 25fps deliverables mixed with 24fps shots, conform frame rate explicitly in `edit-timeline.csv` before final export.

## Step 3: Enforce Single-Duty Reference Budgets

- **MAGI-2**: keep `images + videos + audio <= 20`. Give every reference one explicit duty (`Image 1 = Mei identity & coat`, `Audio 1 = Mei 44.1kHz dry voice stem`) and list `must_not_transfer`.
- **MAGI-2.5**: leverage up to `50` images, `10` videos, and `10` audio clips for multi-character ensemble scenes or location-angle packs without duplicating duties across conflicting assets.
- For `video_edit` and `video_extend` on MAGI-2.5, pass an HTTPS `source_video` placeholder in shared plans and keep `first_frame`/`last_frame` separate.

## Step 4: Audio Policy, Budget Cap & Evidence QA

1. Keep `non_speaker_mouth_state=closed` on listeners; wrong-mouth speech is a **P0 rejection**.
2. Unless intentionally testing MAGI-2.5 directed score on a standalone clip, request **dialogue, Foley, and room tone only (no random music)** so post-mix stays seamless across cuts.
3. Preview costs with user-configurable rates (`python3 scripts/budget_router.py episode.json --strategy quality --rates custom-rates.json`) and log `idempotency_key` in `generation-jobs.csv`.
4. Inspect a 12-frame timecoded contact sheet (`python3 scripts/reference_frames.py sheets clip.mp4 review.jpg`) across every internal cut interval before unlocking downstream blocks.

## Full Suite & Reference Library

- Next in pipeline: `dramake-anti-slop-review` (QA) -> `dramake-delivery-qa` (rough cut & export).
- Install the full Dramake pack (24 bilingual references + 11-model storyboard validator + offline scripts):
  `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en`
- Reference docs on GitHub:
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/model-storyboards.md
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/model-router.md
