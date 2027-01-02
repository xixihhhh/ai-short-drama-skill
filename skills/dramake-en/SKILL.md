---
name: dramake-en
description: English-default entrypoint for the full Dramake AI short drama and short film production pipeline across Codex, Claude Code, OpenClaw, WorkBuddy, and Agent Skills clients. Turns an idea, outline, novel, screenplay, storyboard, or existing media into a coherent, evidence-gated final cut without locking you into one video platform or model.
license: MIT
metadata:
  author: Dramake contributors
  version: 1.7.0
  category: video-production
  tags: ai-video, short-drama, text-to-video, director-pipeline, english, codex, claude-code, openclaw, workbuddy
---

# Dramake (English Standalone Entrypoint)

Use this skill to run the complete **Dramake** director-level AI short drama and short film workflow in English by default—even when installed standalone without sibling skill folders. Dramake is provider-neutral: the user always chooses the execution surface, API, MCP server, local model, and spend cap.

For the full package's offline checks, see [twelve late-2026 model storyboard presets](https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/model-storyboards.md) (including HappyWan / Wan 4.0 45s flagship, MAGI-2 / MAGI-2.5, Meta Muse Video 2, Veo 3.1, Vidu Q3, LTX-2, and retired Sora interception) and [per-shot continuity repairs](https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/episode-continuity.md). Review each proposed field change and validate a copy before continuing.

## Ten Non-Negotiable Production Rules

1. **Active Protagonist**: Removing the protagonist must break the plot—never passive coverage.
2. **Muted Visual Readability**: Primary causality and featured gags must read clearly with audio muted.
3. **Dual-Timescale Structure**: Prefer fewer, longer `generation_block` containers (15–30s when supported) carrying 4–6 timed `edit_beat` units (2–8s each) within a strict event-load budget.
4. **Parent-First Continuity**: Never generate a downstream dependent block before inspecting and accepting its parent clip.
5. **Single Authority per Dimension**: Lock identity, wardrobe topology, recurring props, axis, weather, lighting, and voice anchors with one authoritative reference per dimension.
6. **Physical Causality & Post Text**: Require visible physical order (`approach -> contact -> force -> response -> stable outcome`). Keep crisp logos, phone UI, and stamps out of generated pixels and composite in post.
7. **Quality != Spend Permission**: Separate quality tier (`Sketch`, `Economy`, `Balanced`, `Premium`, `Hero Insert`, `Final Polish`) from spend authorization (`plan-only`, `single-test`, `approved-batch`, `autopilot-with-cap`).
8. **Idempotent Execution**: Track every paid call with a request fingerprint and `idempotency_key`; recover `unknown` timeouts by polling job ID before resubmitting.
9. **Evidence-Based QA**: Never claim media is approved without inspecting paged contact sheets, slow-motion contact peaks, and audio A/B playback.
10. **Clean Deliverables**: Keep internal QA/self-check tables separated from client-facing scripts (`deliverables/` vs `qa/`).

## Seven-Stage Director Pipeline

| Stage | Core Artifact | Mandatory Exit Gate |
|---|---|---|
| **01 Story & Pacing** | `production-brief.md`, 8-point story contract, `story-memory.csv` (for series/IP) | Cold viewer can state goal, obstacle, active choice, and outcome; setup precedes payoff. |
| **02 Canon & Locks** | `character-bible.md`, `prop-bible.md`, `voice-bible.csv` | One reference authority per dimension; rights-cleared voices; `text_plate_id` separated. |
| **03 Space & Storyboard** | `spatial-plan.csv`, `coverage-plan.csv`, `block-manifest.csv`, `shot-plan.csv` | Reachable paths; every shot has `directorial_intention`, `value_before -> value_after`, and one primary camera move. |
| **04 Capability Routing** | `model-card.yaml`, `cost-plan.csv`, `spend-ledger.csv` | Live runtime schema verified (`exact_model_id`, duration/ref caps, audio switch, pricing) + explicit spend cap approved. |
| **05 Gated Execution** | `generation-jobs.csv`, `continuity-ledger.csv` | Idempotent submission; parent accepted + verified tail frame before unlocking child blocks. |
| **06 Anti-Slop QA** | `candidate-scorecard.csv`, `qa-report.md` | Four independent gates pass (narrative, identity/style, physics/continuity, audio/comedy). Pick minimal repair unit. |
| **07 Rough Cut & Delivery** | `edit-timeline.csv`, `roughcut.mp4`, `storyboard.html`, `edit.edl`, `jianying/`, `shot-manifest.json` | Technical preflight (`orientation`, `audio`, `SRT`, hard-cut diff) + cold-viewer pass. |

## Core Prompt Compilation Order

Always compile generation prompts in this fixed sequence and preview the full request before any paid call:
1. Scene context (location, time, weather, medium lock)
2. Active reference duties (`controls` + `must_not_transfer`, `EXACT CAST COUNT`)
3. Spatial topology & initial blocking state
4. Camera contract (`camera_start -> camera_path -> camera_end`, motivation)
5. Timed beat-by-beat action (`0-4s`, `4-9s`, ...)
6. Acting, contact physics (`approach -> contact -> force -> response -> stable outcome`), and dialogue/speaker lock
7. Lighting, ambience, and clean audio policy (explicitly suppress non-diegetic BGM)
8. `MUST-HIT` checkpoints + clean exit state (0.5–0.8s edit handle)
9. High-loss negative constraints only

## Offline Toolchain Commands (When Full Pack Is Installed)

```bash
python3 scripts/init_project.py my-drama --scope pack --lang en --clean-deliverable
python3 scripts/estimate_cost.py cost-plan.csv
python3 scripts/validate_plan.py --delivery --timeline edit-timeline.csv --jobs generation-jobs.csv --candidates candidate-scorecard.csv
python3 scripts/render_roughcut.py --timeline edit-timeline.csv --out-dir dist-review/
python3 scripts/check_export.py final.mp4 --layout portrait --require-audio --srt final.en.srt --scene-list scenes.csv --edit-timeline edit-timeline.csv
python3 scripts/reference_frames.py sheets clip.mp4 review.jpg
```

## Full Suite & Reference Library

- Install the complete repository pack (all 24 bilingual references, 18 templates, and offline Python scripts):
  `npx skills add xixihhhh/ai-short-drama-skill --skill dramake`
- Online full specification & reference library:
  - Full Director Spec: https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/SKILL.en.md
  - 24 Reference Guides: https://github.com/xixihhhh/ai-short-drama-skill/tree/main/skills/dramake/references/en
  - MCP Bridges & `shot-manifest.json` v1.0: https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/mcp-bridges.md
