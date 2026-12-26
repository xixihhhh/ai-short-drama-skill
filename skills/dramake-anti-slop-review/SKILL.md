---
name: dramake-anti-slop-review
description: Run Dramake's four-gate anti-slop QA review—narrative comprehension, identity/style lock, physics/continuity evidence, comedy legibility, blind candidate scoring, minimal repair routing, and --clean-deliverable gating.
license: MIT
metadata:
  author: Dramake contributors
  version: 1.2.0
  category: video-production
  tags: ai-video, qa, anti-slop, physics-check, continuity, comedy-legibility, clean-deliverable
---

# Dramake: Anti-Slop Review & QA Gate

Prevent AI video slop from reaching the edit timeline. Run independent evidence-based review across story, identity, physics, comedy legibility, audio, and deliverable hygiene before accepting any clip or unlocking dependent blocks. Fully self-contained for standalone use.

## Hard Anti-Slop Principle

Never approve a clip without inspecting real frames and audio. Separate the **reviewer role** (detects and grades P0/P1 failures blindly) from the **repair role** (selects the smallest intervention) so one pass never rationalizes its own mistakes.

## Four Independent Review Gates

### Gate 1: Narrative & Cold-Viewer Comprehension
- Can a cold viewer who never read the prompt state the protagonist's **goal, obstacle, active choice, and outcome**?
- Reject technically crisp footage whose causality or emotional turn is unreadable.

### Gate 2: Identity, Recurring Prop & Medium Lock
- Compare frames directly against canonical character, wardrobe topology, prop (`prop_id` / `state_id`), and style/medium masters.
- **P0 Reject**: face/coat morphing, extra or missing cast/creatures, mutated logos/stamps/text, or accidental photoreal <-> anime drift.

### Gate 3: Physics, Space & Continuity Evidence
- Inspect 12-frame paged contact sheets (`python3 scripts/reference_frames.py sheets clip.mp4 review.jpg`) at 0%, 25%, 50%, 75%, and 100%, and slow-step every physical contact peak.
- Verify visible `approach -> contact -> force -> response -> stable outcome`.
- **P0 Reject**: penetration/clipping, teleportation, flipped phone/prop orientation, observed pixel motion opposing planned world/screen vector, or broken doorway/axis geometry.

### Gate 4: Comedy Legibility & Audio/Speaker Lock
- **Muted Comedy Pass**: verify normal baseline -> visible cause -> sightline/occlusion -> audience information advantage -> **0.6–1.0s reaction hold** -> reveal -> macro-story consequence, with at least **3 distinct performance states** per 15–30s block (for animated-actor hybrids, keep exaggerated beats disciplined to ~5%–12% peak timing).
- **Audio & Mouth Pass**: run ASR + human A/B listening. Wrong-mouth speech, cross-bound voices, or synchronized listening-character mouth motion is **P0** and CANNOT be patched with subtitles.

## Blind Candidate Scoring & Minimal Repair Ladder

1. Score takes in `candidate-scorecard.csv` ONLY after binary `MUST-HIT` passes (`review_id,block_id,job_id,blind_candidate_id,must_hit_result,narrative_job,identity_score,spatial_score,physics_score,acting_score,audio_score,editability_score,useful_surprise_score,accepted_ranges,p0_findings,reviewer_role,decision`).
2. Blind hero takes to model name, seed, and cost during scoring.
3. Choose the **smallest failing unit** on the repair ladder:
   `Keep` -> `Trim to accepted_ranges` -> `Post-composite / audio remix` -> `Local edit / extend (e.g. Seedance 2.5)` -> `Bridge shot` -> `Full block reroll` (change ONE variable at a time).

## Clean-Deliverable & Media Verification Gate

Keep internal QA checklists/tables out of user-facing scripts (`deliverables/` vs `qa/`). When the full Dramake pack is installed:

```bash
python3 scripts/init_project.py --clean-script qa/script-draft.md deliverables/script.md
python3 scripts/validate_plan.py --delivery \
  --timeline edit-timeline.csv \
  --jobs generation-jobs.csv \
  --candidates candidate-scorecard.csv
```

## Full Suite & Reference Library

- Next in pipeline: `dramake-delivery-qa` (rough-cut review board, EDL/Jianying, export preflight).
- Install the full Dramake pack (24 reference guides + 18 templates + offline scripts):
  `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en`
- Reference docs on GitHub:
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/qa-and-repair.md
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/physics-and-failure-modes.md
