---
name: dramake-wan3
description: Route 20–45 second multi-beat narrative blocks, uninterrupted long-take dialogue (up to 45s / 70 refs on HappyWan / Wan 4.0, or 20–30s R2V on Wan 3.0 / 3.0 Prime), multi-language & dialect native audio, and video_edit/video_extend passes without vendor lock-in.
license: MIT
metadata:
  author: Dramake contributors
  version: 1.7.0
  category: video-production
  tags: ai-video, happywan, wan-4.0, wan-3, wan-3-prime, long-block, r2v, native-dialogue, model-routing
---

# Dramake: HappyWan (Wan 4.0) & Wan 3.0 / 3.0 Prime Long-Block Routing

Use this skill to route continuous narrative blocks and multi-speaker native dialogue scenes to Alibaba's **HappyWan** (Tongyi Wanxiang + HappyHorse flagship, also known as **Wan 4.0**, up to **45s** & **70 references**) or **Wan 3.0 / Wan 3.0 Prime** (20–30s value long blocks) on any user-chosen API, web UI, or MCP surface. Fully self-contained for standalone use.

## HappyWan (Wan 4.0) vs. Wan 3.0 / 3.0 Prime Comparison

| Capability | **HappyWan (Wan 4.0)** / `happywan-prime` | **Wan 3.0 / 3.0 Prime** |
|---|---|---|
| **Provider Model IDs** | DashScope / ClipForge / MuxGate: `happywan` (`happywan-prime`); OpenRouter / NodeReel: `alibaba/happywan`; fal: `alibaba/happy-wan/text-to-video` | `wan3.0-video` |
| **Duration Window** | **`2–45s`** (50% longer than Wan 3.0; ideal for >30s–45s uninterrupted dialogue one-takes without splitting) | `5–30s` (input video + output <= 30s in R2V) |
| **Resolution & FPS** | `480p / 720p / 1080p` @ 24fps | `720p / 1080p` @ 24fps |
| **Aspect Ratios** | `16:9`, `9:16`, `1:1`, `21:9`, `4:3`, `3:4`, `adaptive` | `16:9`, `9:16`, `1:1`, `4:3`, `3:4`, `21:9`, `adaptive` |
| **Native Audio** | Synchronized dialogue across **30+ languages & regional dialects** + BGM + SFX | Native dialogue, Foley & ambience |
| **Reference Limits** | Up to **70 total** (`image: 50`, `video: 10`, `audio: 10`) | Up to 10 images, 5 videos, 5 audio clips (1–15s each) |
| **Supported Modes** | `t2v`, `first_frame`, `first_last_frame`, `r2v`, **`video_edit`**, **`video_extend`** | `t2v`, `first_frame`, `first_last_frame`, `r2v` (R2V exclusive of keyframes) |
| **Prompt Budget** | Up to **25,000 characters** | Standard concise beat prompt |
| **Best Role** | Uninterrupted **30–45s** multi-turn drama monologues, dialect performances, heavy 70-ref cast packs & `video_edit`/`video_extend` | Value 10–30s narrative coverage & economy/balanced B-roll |

## Six Hard Constraints to Enforce

1. **Resolve Live Runtime Schema First**: Populate a non-secret `model-card.yaml` confirming `exact_model_id` (`happywan` / `alibaba/happywan` / `alibaba/happy-wan/text-to-video` / `wan3.0-video`), active duration cap (`45s` vs `30s`), resolution tier (`480p/720p/1080p`), native-audio switch, reference caps, pricing, and retention (`fresh_until` <= 14 days).
2. **Choose HappyWan (>30s–45s) vs. Wan 3.0 (<=30s)**:
   - Use **HappyWan** when a continuous two-person confrontation or monologue spans **31–45s**, requires **>20 references** (up to 50 images + 10 videos + 10 audio), needs regional dialect / 30+ language lip-sync, or needs `video_edit` / `video_extend`.
   - Use **Wan 3.0** for value-tier 5–30s narrative blocks and atmospheric transitions. Remember Wan 3.0's R2V vs. `first_frame`/`last_frame` exclusivity and `input_video_duration + output_duration <= 30s` budget.
3. **Explicit 1:1 Reference Bindings**: Assign one duty per reference (`Image 1 -> Character A`, `Image 2 -> Character B`, `Audio 1 -> Character A voice`, `Video 1 -> camera arc only`) and list `must_not_transfer`. Even with HappyWan's 70-ref ceiling, never supply conflicting wardrobe/face refs for the same character.
4. **Structured Beats Across 30–45s One-Takes**: Never leave a 35–45s HappyWan shot under-directed. Script **6–9 timed beats** (every 4–6s) with visible physical actions, listener reactions, and prop/wardrobe re-anchoring at the closing beat.
5. **Clean Native Audio Stem**: Lock `visible_mouth_owner` and `non_speaker_mouth_state=closed`; for multi-shot episodes, default to **dialogue, diegetic Foley, and scene ambience only** unless deliberately using HappyWan's native BGM on a self-contained one-take.
6. **Late-Block Drift & Contact-Sheet QA**: Long 20–45s blocks can drift in the final third. For every render:
   - Generate a 12-frame paged contact sheet (`python3 scripts/reference_frames.py sheets clip.mp4 review.jpg`) and inspect **0%, 25%, 50%, 75%, and 100%** for face, wardrobe, dialect/lip-sync, and prop drift.
   - Re-anchor downstream blocks using BOTH the accepted tail frame (`python3 scripts/reference_frames.py tail clip.mp4 tail.png`) AND canonical identity masters—never chain tail-to-tail indefinitely.

## Spend & Recovery Checklist

- All built-in Dramake unit rates are user-configurable reference estimates (never live API quotes); override with `--rates <custom-rates.json>` before spending (`python3 scripts/budget_router.py episode.json --strategy balanced --rates custom-rates.json`).
- Log `request_fingerprint` and `idempotency_key` in `generation-jobs.csv`; on `unknown` timeout, poll by job ID before resubmitting.

## Full Suite & Reference Library

- Next in pipeline: `dramake-anti-slop-review` (QA) -> `dramake-delivery-qa` (rough cut & export).
- Install the full Dramake pack (24 reference guides + 12-model storyboard validator + `model-card.wan3.example.yaml` + offline scripts):
  `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en`
- Reference docs on GitHub:
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/model-storyboards.md
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/model-router.md
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/assets/templates/model-card.wan3.example.yaml
