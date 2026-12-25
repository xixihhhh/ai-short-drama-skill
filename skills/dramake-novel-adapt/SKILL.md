---
name: dramake-novel-adapt
description: Adapt a novel chapter, web-fiction IP, one-line premise, or prose outline into filmable short-drama episode beats, visual hooks, causal reversals, and cross-episode series memory without losing cold-viewer comprehension.
license: MIT
metadata:
  author: Dramake contributors
  version: 1.1.0
  category: video-production
  tags: ai-video, novel-adaptation, screenwriting, short-drama, hooks, pacing, series-memory
---

# Dramake: Novel & Outline Adaptation

Turn long-form fiction, web novels, brand briefs, or raw premises into tight, filmable episode beats, visual hooks, and structured series memory before anyone writes a video prompt. Fully self-contained for standalone use.

## When to Use

- Adapting a multi-chapter novel or serialized IP into 60–180s episodes (Douyin, Hongguo Short Drama, TikTok, YouTube Shorts, or 16:9 shorts).
- Turning a 300-word story or one-sentence premise into 2–3 filmable directions with clear causal stakes.
- Repairing slow openings, exposition dumps, random scene jumps, or unplanted plot twists.

## Step 1: Select Deliverable Format

| Format | Target Runtime | Core Structural Rule |
|---|---|---|
| **Microshort** | 15–45s | Single reversal or gag; visible hook in 0–2s; 1–2 generation blocks. |
| **Standalone Short** | 45–120s | Complete arc with visible plant + payoff; 3–5 generation blocks. |
| **Anthology Episode** | 1–4 min | Recurring cast/world rules; independent episode payoff + repeatable closing ritual. |
| **Serialized Drama** | 1–4 min/ep | Resolve one immediate choice per episode AND advance one observable season fact; cliffhanger never replaces episode payoff. |

## Step 2: Build the Eight-Point Story Contract

Every episode draft MUST define all eight points explicitly before storyboarding:

1. **Viewer Promise**: One concrete sentence stating what the viewer watches to find out.
2. **0–3s Visual Hook**: Action-in-motion conflict or visual anomaly (avoid static talking-head exposition).
3. **Protagonist Agency**: Specific motivation where removing the protagonist breaks the causal chain.
4. **Visible Goal & Obstacle**: Both readable with sound muted.
5. **Escalation Cadence**: A concrete complication or tactic shift every 4–8 seconds.
6. **Value Turn (`value_before -> value_after`)**: Measurable relationship, power, or emotional shift.
7. **Planted Reversal / Payoff**: Every twist requires an earlier visible prop, habit, or rule setup.
8. **Final Button / Cliffhanger**: Memorable closing image or season-hook fact.

## Step 3: High-Density Short-Drama Pacing Preset (60–120s)

When adapting for Douyin / Hongguo / TikTok vertical drama:
- Visible conflict within **3 seconds**; immediate episode objective within **10 seconds**.
- **18–24 effective beats** per 90s (an effective beat is a narrative state change—NOT a line, cut, or API call).
- One closed micro-task every **15–25 seconds**; **4–7 micro-turns** serving **one fixed macro goal**.
- Every scene change needs a causal bridge (object handoff, eyeline/sound bridge, or direct consequence).

## Step 4: Series Memory Table (`story-memory.csv`)

For novels or multi-episode runs, never dump raw chapters into prompts. Slice source chapters into structured memory rows with these core columns:

```csv
memory_id,scope,entity_id,fact_type,fact_summary,known_by,unknown_to,valid_from,valid_to,planted_in,payoff_in,source_anchor,resume_cursor,status
```

- Track **character knowledge asymmetry** (`known_by` vs `unknown_to`) so characters never act on secrets they haven't learned yet.
- Record `valid_from` / `valid_to` episode/scene ranges and `resume_cursor` so multi-episode adaptation stays resumable without contradiction.

## Step 5: Cold-Viewer & Clean-Deliverable Gate

Reject and revise the beat sheet if:
- A cold viewer who never read the source cannot state the protagonist's goal, obstacle, active choice, and outcome.
- Any reversal relies on last-second spoken backstory instead of an earlier visible plant.
- Internal QA checklists leak into the client-facing script (keep internal notes in `qa/`, clean script in `deliverables/`).

## Deliverables Checklist

- `production-brief.md`: format, platform, aspect ratio (`9:16` / `16:9`), audience, tone, visual medium lock, spend mode.
- Episode beat sheet with Eight-Point Story Contract and `value_before -> value_after` per beat.
- `story-memory.csv` (for novels/serialized projects).
- Optional CLI check (when full Dramake pack is installed):
  `python3 scripts/validate_plan.py --story-memory story-memory.csv`

## Full Suite & Next Sub-Skills

- Next in pipeline: `dramake-character-bible` (cast/prop/voice canon) -> `dramake-storyboard` (blocks & shots).
- Install the full Dramake pack (24 reference guides + 18 templates + offline validators):
  `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en`
- Reference docs on GitHub:
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/story-and-pacing.md
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/series-memory-and-source-adaptation.md
