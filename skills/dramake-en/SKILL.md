---
name: dramake-en
description: English-default entrypoint for the full Dramake AI short drama and short film production pipeline across Codex, Claude Code, OpenClaw, WorkBuddy, and Agent Skills clients. Turns an idea, outline, novel, screenplay, storyboard, or existing media into a coherent, evidence-gated final cut without locking you into one video platform or model.
license: MIT
metadata:
  author: Dramake contributors
  version: 1.0.0
  category: video-production
  tags: ai-video, short-drama, text-to-video, director-pipeline, english, codex, claude-code, openclaw, workbuddy
---

# Dramake (English Entrypoint)

Use this skill when you want the complete **Dramake** director-level short-drama workflow in English by default. It wraps the full English specification in [SKILL.en.md](../dramake/SKILL.en.md) and routes into Dramake's shared English references, templates, and deterministic CLI validators.

Dramake is provider-neutral: the user always chooses the execution surface, API, MCP server, local model, and spend ceiling.

## Non-Negotiable Production Rules

1. Every protagonist must causally change the outcome—never serve as passive coverage.
2. Primary causality and featured gags must read clearly with audio muted.
3. Prefer fewer, longer `generation_block` containers (15–30s when supported) carrying 4–6 timed `edit_beat` units, within a strict event-load budget.
4. Never generate a downstream continuity block before inspecting and accepting its parent clip.
5. Lock identity, wardrobe topology, recurring props, axis, weather, lighting, and audio boundaries.
6. Require visible physical order (`approach → contact → force → response → stable outcome`) and keep crisp text/UI out of generated pixels (composite in post).
7. Separate quality tier (`Sketch`, `Economy`, `Balanced`, `Premium`, `Hero Insert`, `Final Polish`) from spend authorization (`plan-only`, `single-test`, `approved-batch`, `autopilot-with-cap`).
8. Never claim media is approved without real frame-step, playback, and audio evidence.

## Pipeline Overview

1. **Scaffold & Brief** — Run `python3 scripts/init_project.py` (with `--clean-deliverable` separating `deliverables/` and `qa/`, only for multi-artifact runs; keep local repairs minimal) and fill [production-brief.md](../dramake/assets/templates/en/production-brief.md).
2. **Story & Pacing** — Build a cold-viewer-verifiable story contract using [story-and-pacing.md](../dramake/references/en/story-and-pacing.md) (or delegate to `dramake-novel-adapt`).
3. **Canon & Reference Graph** — Lock characters, recurring props, voices, and series memory via [identity-voice-and-reference-locks.md](../dramake/references/en/identity-voice-and-reference-locks.md) and [prop-bible.md](../dramake/assets/templates/en/prop-bible.md) (or `dramake-character-bible`).
4. **Spatial Blocking & Storyboard** — Compile dual-timescale `block-manifest.csv`, `shot-plan.csv`, and `spatial-plan.csv` using [generation-blocks-and-edit-beats.md](../dramake/references/en/generation-blocks-and-edit-beats.md) (or `dramake-storyboard`).
5. **Capability Routing & Spend Control** — Verify live runtime schemas with [model-router.md](../dramake/references/en/model-router.md), check budget with `python3 scripts/estimate_cost.py`, and route blocks to Wan 3 (`dramake-wan3`), Seedance 2.5 (`dramake-seedance25`), MiniMax H3 (`dramake-minimax-h3`), Kling 3 Omni, or self-hosted routes.
6. **Gated Execution & Anti-Slop QA** — Track jobs with idempotency keys in `generation-jobs.csv`, inspect contact sheets and slow-motion contact peaks via [qa-and-repair.md](../dramake/references/en/qa-and-repair.md) (or `dramake-anti-slop-review`).
7. **Rough Cut, Delivery & MCP Handoff** — Validate with `python3 scripts/validate_plan.py --delivery`, keep user-facing scripts clean with `init_project.py --clean-deliverable` / `--clean-script`, preview/export via `python3 scripts/render_roughcut.py`, verify exports with `python3 scripts/check_export.py`, and hand off to `clipforge-mcp`, `hotclip-mcp`, or `ffmpeg-skill` via [mcp-bridges.md](../dramake/references/en/mcp-bridges.md) (or `dramake-delivery-qa`).

## Core Pointers

- Full English Director Spec: [skills/dramake/SKILL.en.md](../dramake/SKILL.en.md)
- Production State Machine: [project-state.md](../dramake/references/en/project-state.md)
- Prompt Compiler: [prompt-compiler.md](../dramake/references/en/prompt-compiler.md)
- MCP Bridges & `shot-manifest.json`: [mcp-bridges.md](../dramake/references/en/mcp-bridges.md)
