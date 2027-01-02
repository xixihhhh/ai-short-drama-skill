---
name: dramake-storyboard
description: Design dual-timescale AI video block manifests, motivated shot plans, spatial blocking maps, coverage auditions, and compiled director prompts so long video blocks stay tightly paced, spatially coherent, and cleanly joinable.
license: MIT
metadata:
  author: Dramake contributors
  version: 1.7.1
  category: video-production
  tags: ai-video, storyboard, blocking, shot-plan, continuity, prompt-compiler, short-drama
---

# Dramake: Storyboard & Spatial Blocking

Bridge approved scripts and canon bibles into executable, continuity-checked block manifests, spatial maps, shot plans, and compiled generation prompts. Fully self-contained for standalone use.

## When to Use

- Breaking a 45–240s script into fewer, longer `generation_block` containers (8–30s) with crisp 2–8s `edit_beat` rhythm.
- Staging multi-character entrances, chases, mirrors, giant scale, vehicles, or complex interiors.
- Fixing static talking heads, arbitrary camera stacking, or unjoinable external cuts.
- Designing separate `9:16` portrait and `16:9` landscape compositions from one shared story canon.

## Check the model before timing a shot

For each shot write the opening state, subject, motivated camera move, timed actions, speaker and sound cues, then the closing state. Split overlong shots into balanced lengths. Hand the last pose and prop ownership to the next shot.

- HappyWan (Wan 4.0), 2–45s single-pass flagship (480p/720p/1080p 24fps, 70 refs = 50 img / 10 vid / 10 aud, 30+ languages & dialects, `video_edit`/`video_extend`, 25k chars); ideal for uninterrupted 31–45s dialogue one-takes.
- Seedance 2.6 / Flash, 4–30s. Assign image, motion and voice references separate roles. In frame modes let the opening frame set the ratio.
- MAGI-2 / MAGI-2.5, 4–30s native 1080p 25fps with time-interval cuts (`[0-4s] ...`). MAGI-2 caps combined refs at 20; MAGI-2.5 supports 70 refs (50 img / 10 vid / 10 aud) plus `video_edit`/`video_extend`.
- Meta Muse Video 2, 4–30s native **720p 24fps** (external upscale needed for 1080p/4K), 6 aspect ratios, quoted+timecode dialogue, up to 20 images, `continue-video`.
- Veo 3.1, strict **4/6/8s discrete** cinematic slots; Vidu Q3, 1–16s multi-image character lock (zh/en/ja); LTX-2, 2–20s 4K 50fps open-source DiT.
- Wan 3.0, 5–30s; Kling 4.5, 10–45s; MiniMax H3, 2–15s (4s standard minimum). Retired OpenAI Sora API models (`sora`/`sora-2`/`sora-2-pro`, shut down 2026-09-24) are blocked automatically.

These are planning presets. Verify the active endpoint before generating. The full pack includes [executable storyboard examples](https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/model-storyboards.md).

## Step 1: Spatial Topology Map (`spatial-plan.csv`)

Lock physical geography BEFORE writing any shot prompt:
- Required columns: `scene_id,location_id,anchor_objects,doorways_connectivity,light_direction,camera_axis,character_start,character_path,character_end,scale_or_reflection_rule,reverse_check`
- Every character movement MUST have a physically reachable `start -> path -> end` without teleporting through walls or crossing the 180-degree axis unexpectedly.
- For mirrors, reflections, or giant/miniature scale, specify foreground/background anchors explicitly.

## Step 2: Dual-Timescale Block Manifest (`block-manifest.csv`)

Separate long **generation containers** from short **editing rhythm**:
- **20–30s block**: must carry **4–6 timed `edit_beat` units** (never 1 sparse static beat).
- **10–15s block**: carry **2–3 timed `edit_beat` units**.
- Reserve **0.5–0.8s active edit handles** at block entry/exit so downstream cuts never land mid-blink or mid-syllable.
- Treat new locations or time jumps as **scene boundaries**: re-anchor from canon masters and reset output-chain depth.
- Required core columns:
  `block_id,scene_id,parent_block_id,purpose,aspect_ratio,location_time,generated_duration_s,edit_beats,internal_shots,directorial_intention,value_before,value_after,entry_state,exit_state,selected_route,reference_authority,dialogue_route,voice_ids,physical_event_contract,impact_role,candidate_status`

## Step 3: Shot Plan & Physical Contracts (`shot-plan.csv`)

Every shot inside a block MUST answer "why this frame?" and obey one primary camera move:
- Required core columns:
  `shot_id,scene_id,block_id,edit_beat,start_s,end_s,directorial_intention,value_before,value_after,subject_action,listener_or_world_reaction,camera_start,camera_path,camera_motivation,camera_end,subject_endpoint,screen_direction,reference_authority,canonical_prop_ids,prop_state_ids,text_plate_ids,dialogue_or_sound,audio_in,audio_out,transition_in,transition_out`
- For any physical contact, turn, collision, or object handoff, ALSO fill:
  `physical_start_state,control_input,world_motion_vector,screen_motion_vector,physical_phase_sequence,physical_end_state`
  using the mandatory 5-step order: `approach -> contact -> force -> response -> stable outcome`.
- Put at most **one** high-risk physical chain inside a single block.

## Step 4: Fixed-Order Prompt Compiler

Compile every block prompt in this strict sequence and preview the full request before spending:

1. **Scene Context**: location, time, weather, medium lock (`9:16` or `16:9` composition framing).
2. **ACTIVE REFERENCES**: exact 1:1 duty per asset (`Image 1 = Identity`, `Audio 1 = Voice A`) + `must_not_transfer` + `EXACT CAST COUNT`.
3. **Spatial & Entry State**: anchors, screen direction, starting postures matching parent `observed_exit_state`.
4. **Camera Contract**: `camera_start -> camera_path -> camera_end` + motivation (one primary move per beat).
5. **ACTION TIMING**: timestamped beats (`0.0-3.0s`, `3.0-7.5s`, ...) with visible cause and listener reaction.
6. **Physics & Audio**: contact phase sequence + speaker/mouth lock (`non_speaker_mouth_state=closed`) + clean diegetic audio only (no non-diegetic BGM).
7. **MUST-HIT & Exit State**: non-negotiable binary pass checkpoints + stable tail pose.
8. **Negatives**: targeted high-loss bans only (no mutated text/UI, no extra limbs/cast, no music bleed).

## Step 5: Deterministic Cross-File Validation

When the full Dramake pack is installed, run before spending a cent:

```bash
python3 scripts/validate_plan.py \
  --continuity continuity-ledger.csv \
  --block-manifest block-manifest.csv \
  --shot-plan shot-plan.csv \
  --spatial spatial-plan.csv \
  --coverage coverage-plan.csv \
  --voice-bible voice-bible.csv \
  --audio-continuity audio-continuity.csv
```

## Full Suite & Next Sub-Skills

- Next in pipeline: `dramake-magi2`, `dramake-muse2`, `dramake-wan3`, `dramake-seedance25`, or `dramake-minimax-h3` (routing) -> `dramake-anti-slop-review` (QA).
- Install the full Dramake pack (24 reference guides + 18 templates + offline validators):
  `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en`
- Reference docs on GitHub:
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/generation-blocks-and-edit-beats.md
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/prompt-compiler.md
