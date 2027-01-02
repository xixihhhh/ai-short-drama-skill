---
name: dramake-muse2
description: Route high-value 4–30s dialogue performances, quoted-timecode speech directing, voice-timbre binding, 20-image reference packs, and continue-video extensions to Meta Muse Video 2 while managing its native 720p 24fps upscale boundary.
license: MIT
metadata:
  author: Dramake contributors
  version: 1.7.0
  category: video-production
  tags: ai-video, muse-video-2, meta, dialogue-acting, continue-video, 720p-native, budget-routing, model-routing
---

# Dramake: Meta Muse Video 2 Dialogue & Value Routing

Use this skill to route 4–30s dialogue performances, quoted-timecode line directing, voice-timbre control, up to 20 reference images, and `continue-video` shot extensions to **Meta Muse Video 2** (`meta/muse-video-2`, released Dec 2026) on any user-chosen API, web UI, or MCP surface. Fully self-contained for standalone use.

## Core Specifications & Native 720p Rule

| Field | Meta Muse Video 2 Specification |
|---|---|
| **Official Model ID** | `meta/muse-video-2` |
| **Duration Window** | `4–30s` continuous generation |
| **Native Resolution & FPS** | **Native 720p 24fps ONLY** — delivering `1080p` or `4K` requires an external post-production upscaler (`upscale_required` warning in Dramake validator) |
| **Aspect Ratios (6)** | `16:9`, `9:16`, `1:1`, `4:3`, `3:4`, `21:9` |
| **Supported Modes** | `t2v`, `first_frame`, `first_last_frame`, `r2v`, `continue-video` |
| **Reference Limits** | Up to **20 reference images** + voice timbre audio references (`audio: 5`) |
| **Audio & Dialogue** | Native dialogue, SFX & score; quoted + timecode line directing & voice timbre binding |
| **Configurable Budget Tier** | Reference estimate `$0.08/s` (user-configurable planning estimate, NOT live API pricing—override via `--rates`) |

> **Deprecated Model Guard**: OpenAI Sora API (`sora`, `sora-2`, `sora-2-pro`) shut down on `2026-09-24`. Meta Muse Video 2 is a primary high-value replacement for dialogue-heavy drama beats.

## Step 1: Plan the 720p Native -> Final Delivery Path

- Accept native **720p 24fps** during drafting, dialogue auditions, and balanced-tier episode generation.
- If the target channel requires **1080p or 4K**, budget an explicit **Final Polish** external upscale pass **only after** narrative, acting, lip-sync, and continuity pass review—never pay to upscale rejected takes.
- Run Dramake's offline validator (`python3 scripts/validate_plan.py --model-shots model-shots.json --report-json -`); setting `"resolution": "1080p"` or `"4K"` triggers an explicit `upscale_required` reminder.

## Step 2: Direct Dialogue with Quoted Timecodes & Voice Timbre

Muse Video 2 excels when spoken beats, physical micro-acting, and voice references are paired cleanly:
- Anchor each beat at increasing timestamps from `0s` and wrap dialogue in explicit quotes:
  - `[0s] Jin lifts his collar near his chin. Sync fabric brush.`
  - `[2s] He speaks steadily without blinking. Jin says "The silver key is secured. Meet me at six."`
- Bind a clean, music-free voice timbre clip per speaker (`Audio 1 -> Jin`) and keep `non_speaker_mouth_state=closed` on listeners.
- For consistent cross-cut mixing across an episode, default to **dialogue, Foley, and room tone only**; use native score only on self-contained scenes or deliberate test beats.

## Step 3: `continue-video` & 20-Image Canon Discipline

- Use `continue-video` (with HTTPS `source_video` placeholder in shared manifests) to extend an approved performance seamlessly across a beat without hard-cutting.
- Never chain `continue-video` blindly across more than 2–3 generations without re-anchoring canonical character/prop reference images (up to 20 images supported).
- Keep `first_frame` / `last_frame` separate from `continue-video` and `r2v`.

## Step 4: Balanced & Economy Episode Routing

- In **Balanced** episodes, route routine emotional/dialogue performances to `muse-video-2` (`$0.08/s` reference), reserving `seedance-2.6` / `magi-2` for anchor hooks and complex big-scene action.
- In **Economy** episodes, pair `muse-video-2` (dialogue) with `ltx-2` (local open-source 4K 50fps DiT) and local static plates (`python3 scripts/budget_router.py episode.json --strategy economy --rates my-rates.json`).
- Inspect 12-frame timecoded contact sheets (`python3 scripts/reference_frames.py sheets clip.mp4 review.jpg`) and run ASR + human A/B voice review before accepting any clip.

## Full Suite & Reference Library

- Next in pipeline: `dramake-anti-slop-review` (QA) -> `dramake-delivery-qa` (rough cut & export).
- Install the full Dramake pack (24 bilingual references + 11-model storyboard validator + offline scripts):
  `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en`
- Reference docs on GitHub:
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/model-storyboards.md
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/model-router.md
