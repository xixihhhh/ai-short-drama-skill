---
name: dramake-minimax-h3
description: Route 4–15 second high-motion hero inserts, impact shots, sensory peaks, high-resolution selective beats, and tight first/last-frame bridges to MiniMax H3 / H3 Max without overspending on ordinary coverage.
license: MIT
metadata:
  author: Dramake contributors
  version: 1.6.0
  category: video-production
  tags: ai-video, minimax-h3, hero-insert, impact-shot, first-last-frame, model-routing
---

# Dramake: MiniMax H3 / H3 Max Hero-Shot Routing

Use this skill to concentrate **Hero Insert** budget on short, high-impact audiovisual shots—hooks, collisions, rapid choreography, emotional close-ups, product reveals, or strict `first_frame` / `last_frame` bridges—using **MiniMax H3 / H3 Max** on any user-chosen execution surface. Fully self-contained for standalone use.

## When to Use MiniMax H3 / H3 Max

Dramake plans 2–15s H3 inserts in 16:9 or 9:16 with native sound. For a 2–3s edit, generate at least 4s on standard H3 and trim the hold in post. Verify the minimum for other variants independently.

- **4–15s high-motion hero inserts & sensory peaks** where flat wide coverage kills excitement.
- **Strict `first_frame` / `last_frame` visual bridges** connecting two approved keyframes.
- **Selective high-resolution (up to native 2K where supported)** climax or product-reveal beats while ordinary dialogue stays on economical long-block routes (Wan 3 / Seedance).

## Step 1: Confirm Live Schema & Hero Budget Cap

- Verify exact runtime model ID, duration options (4–15s), resolution tiers, native stereo audio controls, and per-shot cost on the active surface before generating.
- Keep `Hero Insert` spend strictly inside the approved cap (`python3 scripts/estimate_cost.py cost-plan.csv`); never burn Hero budget on ordinary dialogue or static exposition.

## Step 2: Impact Shot Grammar (`impact_role` & `impact_pattern`)

Assign one explicit `impact_role` (`hook_peak`, `climax_hit`, `product_reveal`, `bridge_transition`) and stage the full 6-beat impact arc:
1. **Setup**: establish subject, target, and spatial clearance clearly.
2. **Approach**: accelerate along one unmistakable world/screen vector.
3. **Near-Lens Occlusion / Scale Growth**: dramatic perspective compression or foreground sweep.
4. **Synchronized Impact Endpoint**: crisp visual contact locked to diegetic SFX peak.
5. **Motivated Camera Jolt / Response**: physical camera reaction caused by the hit—never random wobble.
6. **Visible Consequence / Recovery**: aftermath settles into a clean exit state (`0.5–0.8s` edit handle).

## Step 3: Strict Physical Event Contract

Put **at most ONE** high-risk physical chain (reverse, turn, detachment, collision, throw/catch) inside each block, and specify all six fields explicitly in `shot-plan.csv`:

```csv
physical_start_state,control_input,world_motion_vector,screen_motion_vector,physical_phase_sequence,physical_end_state
```

- Enforce the causal 5-step phase order: `approach -> contact -> force -> response -> stable outcome`.
- State BOTH `world_motion_vector` (e.g., "car reverses toward rear gate") and `screen_motion_vector` (e.g., "chassis translates left-to-right across frame") so directional reversals are immediately auditable.

## Step 4: Soundscape & Single-Duty References

- Separate visual action beats, synchronized diegetic SFX/dialogue, scene ambience, and non-diegetic music policy (default to **music-free stems** so final post-mix stays seamless across cuts).
- Give every reference asset one primary duty (`identity`, `composition`, or `motion`) with explicit `must_not_transfer`.

## Step 5: Frame-Step Pixel Acceptance

- Extract a contact sheet (`python3 scripts/reference_frames.py sheets clip.mp4 review.jpg`) and slow-step every contact peak frame-by-frame.
- **Automatic P0 rejection**: a prompt asking for reverse motion whose rendered pixels move forward, penetration/clipping at contact, detached props teleporting, or broken exit continuity.

## Full Suite & Reference Library

- Next in pipeline: `dramake-anti-slop-review` (QA) -> `dramake-delivery-qa` (rough cut & export).
- Install the full Dramake pack (24 reference guides + 18 templates + offline scripts):
  `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en`
- Reference docs on GitHub:
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/physics-and-failure-modes.md
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/directing-camera-and-pacing.md
