---
name: dramake-wan3
description: Route 20–30 second multi-beat narrative blocks and reference-driven multi-speaker native dialogue to Wan 3.0 / Wan 3.0 Prime while respecting R2V vs first/last-frame exclusivity, input-video duration budgets, and late-block drift checks.
license: MIT
metadata:
  author: Dramake contributors
  version: 1.1.0
  category: video-production
  tags: ai-video, wan-3, wan-3-prime, long-block, r2v, native-dialogue, model-routing
---

# Dramake: Wan 3.0 / 3.0 Prime Long-Block Routing

Use this skill to route 20–30 second multi-beat narrative blocks, economy/balanced 720p/1080p runs, or reference-driven multi-character native dialogue scenes to **Wan 3.0 / Wan 3.0 Prime** on any user-chosen API, web UI, or hosted surface. Fully self-contained for standalone use.

## When to Use Wan 3.0 / 3.0 Prime

- Cutting down external hard seams across **20–30s continuous narrative scenes** carrying **4–6 timed `edit_beat` units**.
- Multi-character **R2V native dialogue** where canonical character images, optional motion/material video, and clean speaker voice stems are bound 1:1.
- Economy and Balanced production tiers where coherent long-block staging outperforms dozens of disconnected 5s clips.

## Six Hard Constraints to Enforce

1. **Resolve Live Runtime Schema First**: Before submitting paid jobs, populate a non-secret `model-card.yaml` confirming `exact_model_id`, `duration_seconds` (5–30s), `resolutions` (`720p`/`1080p`), `aspect_ratios`, native-audio switch, reference caps, pricing, and retention on the active surface (`fresh_until` <= 14 days).
2. **R2V vs First/Last-Frame Exclusivity**: On documented Wan 3 R2V routes, mixed reference media (`reference_images` / `reference_videos` / `reference_audio`) is **mutually exclusive** with `first_frame` / `last_frame`. Never combine them in one request:
   - Pick **R2V** when character identity, multi-speaker voice binding, and natural acting dominate.
   - Pick **First/Last-Frame** when exact boundary framing or transition geometry dominates.
3. **Input-Video + Output Duration Budget (<= 30s)**: On documented Wan 3 R2V routes, `input_video_duration + output_duration <= 30s`. If you supply a 6s motion/material video reference, cap output duration to <= 24s.
4. **Explicit 1:1 Reference Bindings**: Write explicit mapping lines in the prompt (`Image 1 -> Character A`, `Image 2 -> Character B`, `Audio 1 -> Character A`, `Audio 2 -> Character B`) and forbid cross-binding. Remember: references express control intent, not a guarantee—always verify real output.
5. **Clean Native Audio Stem**: Explicitly request **dialogue, diegetic Foley, and scene ambience only—no non-diegetic background music and no singing**. Lock `visible_mouth_owner` and `non_speaker_mouth_state=closed`; unify BGM and room-tone bridges in post.
6. **Late-Block Drift & Contact-Sheet QA**: Long 20–30s blocks commonly drift after ~18–22s. For every render:
   - Generate a 12-frame paged contact sheet (`python3 scripts/reference_frames.py sheets clip.mp4 review.jpg`) and inspect **0%, 25%, 50%, 75%, and 100%** for late face, wardrobe, anatomy, prop, or voice drift.
   - Re-anchor downstream blocks using BOTH the accepted tail frame (`python3 scripts/reference_frames.py tail clip.mp4 tail.png`) AND canonical identity masters—never chain tail-to-tail indefinitely.

## Spend & Recovery Checklist

- Separate quality tier (`Economy` / `Balanced`) from spend authorization (`plan-only`, `single-test`, `approved-batch`, `autopilot-with-cap`).
- Preview full request + cost (`python3 scripts/estimate_cost.py cost-plan.csv`) before paying.
- Log `request_fingerprint` and `idempotency_key` in `generation-jobs.csv`; on `unknown` timeout, poll by job ID before resubmitting.

## Full Suite & Reference Library

- Next in pipeline: `dramake-anti-slop-review` (QA) -> `dramake-delivery-qa` (rough cut & export).
- Install the full Dramake pack (24 reference guides + `model-card.wan3.example.yaml` + offline scripts):
  `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en`
- Reference docs on GitHub:
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/model-router.md
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/assets/templates/model-card.wan3.example.yaml
