---
name: dramake-seedance25
description: Route high-value dialogue, rich multimodal image/video/audio referencing, reference-audio continuity, and surgical edit/extend repairs to Seedance 2.5 (plus Seedance 2.0 / Fast previews) without vendor lock-in.
license: MIT
metadata:
  author: Dramake contributors
  version: 1.1.0
  category: video-production
  tags: ai-video, seedance, seedance-2.5, multimodal-r2v, native-audio, edit-extend, model-routing
---

# Dramake: Seedance 2.5 Multimodal Routing

Use this skill to route high-value dialogue, multimodal reference-to-video, reference-audio continuity, or targeted `edit` / `extend` repairs to **Seedance 2.5** (plus **Seedance 2.0 / 2.0 Fast** for balanced shots and low-cost previews) on any user-chosen API, web UI, or MCP surface. Fully self-contained for standalone use.

## Capability Sweet Spot & Tier Split

| Route | Best Role | Watch-Outs |
|---|---|---|
| **Seedance 2.5** | High-value 15–30s native dialogue, mixed image/video/audio conditioning, voice-anchored acting, and surgical `edit`/`extend` repairs | Higher cost on ordinary coverage; prevent reference overload; suppress unintended BGM |
| **Seedance 2.0** | Balanced 4–15s transitions and shorter dialogue scenes | More external seams across long stories |
| **Seedance 2.0 Fast** | Coverage auditions, blocking tests, low-cost alternates | Never waive final QA if promoted to final cut |

## Step 1: Verify Live Runtime Schema First

Never assume static family limits—verify on the user's active execution surface and record a non-secret `model-card.yaml` before submitting paid jobs:
- `exact_model_id`, `provider`, `surface`, `checked_at`, `fresh_until` (<= 14 days)
- Supported modes (`t2v`, `i2v`, `r2v`, `edit`, `extend`), `duration_seconds` (typically 4–30s), `resolutions`, `aspect_ratios`
- Reference count/duration caps (`reference_images`, `reference_videos`, `reference_audio`), native audio switch, pricing per second, upload/retention terms

## Step 2: Enforce Single-Duty Reference Bindings

Overloading one asset with identity + motion + lighting causes drift. Assign **one primary duty** per reference and list `must_not_transfer`:
- `Image 1 -> Character A` (identity & wardrobe topology only; ignore studio background)
- `Image 2 -> Character B` (identity & wardrobe topology only)
- `Video 1 -> Motion / Camera / Material` (transfer movement or texture only; `must_not_transfer: source face/wardrobe`)
- `Audio 1 -> Character A clean dry voice stem` (forbid binding to Character B)

## Step 3: Audio & Speaker Continuity Contract (`audio-continuity.csv`)

Lock dialogue and prevent background-music pollution before generating:
- Required fields: `block_id,scene_id,active_speaker,voice_id,source_type,visible_mouth_owner,non_speaker_mouth_state,turn_order,ambience_in,ambience_out,bgm_phrase_in,bgm_phrase_out,loudness_target`
- Set `non_speaker_mouth_state=closed` when listening; wrong-mouth speech is a **P0 rejection**.
- Prompt explicitly for **clean dialogue, diegetic Foley, and scene ambience only — NO non-diegetic background music** so post-mix stays consistent across cuts.

## Step 4: Budget Authorization & Surgical Edit/Extend Policy

1. Confirm authorization mode (`plan-only`, `single-test`, `approved-batch`, `autopilot-with-cap`) and cap retries before calling any paid endpoint (`python3 scripts/estimate_cost.py cost-plan.csv`).
2. Track every request in `generation-jobs.csv` with `request_fingerprint` and `idempotency_key`; on timeout (`unknown`), poll by job ID before ever resubmitting.
3. **Prefer `edit` / `extend` over full reroll**: when a clip passes story and cast identity but fails one gesture, prop state, or tail join, run a bounded Seedance 2.5 `edit` or `extend` rather than paying for a full regeneration.

## Step 5: Evidence Acceptance Before Unlocking Children

- Inspect a 12-frame paged contact sheet (`python3 scripts/reference_frames.py sheets clip.mp4 review.jpg`), slow-step contact peaks, and run ASR + human A/B voice comparison against `voice-bible.csv`.
- Mark `accepted` and extract the verified tail frame (`python3 scripts/reference_frames.py tail clip.mp4 tail.png`) before unlocking any dependent block.

## Full Suite & Reference Library

- Next in pipeline: `dramake-anti-slop-review` (QA) -> `dramake-delivery-qa` (rough cut & export).
- Install the full Dramake pack (24 reference guides + starter `model-card.seedance25.example.yaml` + offline scripts):
  `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en`
- Reference docs on GitHub:
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/model-router.md
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/assets/templates/model-card.seedance25.example.yaml
