<div align="center">

# Dramake

### Turn one piece of text into a coherent, publishable AI short drama

A director-level, provider-neutral Agent Skill pack for everyday creators and film teams. Start from a premise, novel, screenplay, or existing footage—with explicit story, identity, physics, audio, budget, and delivery gates.

**[English](README.md) | [简体中文](README.zh-CN.md)** · [Quick start](#quick-start) · [Modular skills](#modular-skills) · [v1.0 Toolchain](#v1-toolchain) · [Model routing](#model-routing) · [Ecosystem](#ecosystem) · [Docs](#docs)

<p>
  <a href="https://github.com/xixihhhh/ai-short-drama-skill/actions/workflows/ci.yml"><img src="https://github.com/xixihhhh/ai-short-drama-skill/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/xixihhhh/ai-short-drama-skill/releases/latest"><img src="https://img.shields.io/github/v/release/xixihhhh/ai-short-drama-skill?style=flat-square&amp;color=7c3aed" alt="Release"></a>
  <a href="skills/dramake/SKILL.en.md"><img src="https://img.shields.io/badge/Skill-v1.0.0-2563eb?style=flat-square" alt="Skill v1.0.0"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/docs-English%20%7C%20简体中文-0891b2?style=flat-square" alt="English and Simplified Chinese"></a>
  <a href="#modular-skills"><img src="https://img.shields.io/badge/agents-Codex%20%7C%20Claude_Code%20%7C%20OpenClaw%20%7C%20WorkBuddy-f97316?style=flat-square" alt="Codex, Claude Code, OpenClaw, and WorkBuddy"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111827?style=flat-square" alt="MIT License"></a>
</p>

<br>

<img src="assets/dramake-cover.png" alt="Dramake connects text, screenplay, storyboard, AI video generation, dubbing, editing, and QA" width="100%">

</div>

> Dramake is not a prompt pile. It puts story, character/prop canon, spatial blocking, model routing, sound, spend control, anti-slop QA, and NLE delivery into one traceable production line—so the result feels like a film instead of a pile of unrelated clips.

Built for **Codex**, **Claude Code**, **OpenClaw**, **WorkBuddy**, and any client supporting `SKILL.md` / Agent Skills. Works for Douyin, Hongguo Short Drama, TikTok, YouTube Shorts, WeChat Channels, Kuaishou, and Bilibili across live action, standalone shorts, anthology episodes, serialized drama, pets, anthropomorphic fantasy, animation/motion comics, UGC, and branded narratives. The user always chooses the execution platform, API, MCP server, and model surface.

## Watch the Bundled Sample: *The Last Letter*

[![The Last Letter — 3-shot portrait storyboard](examples/last-letter/media/storyboard.webp)](examples/last-letter/media/last-letter.mp4)

**[Play / Download *The Last Letter* (8s, 9:16 MP4)](examples/last-letter/media/last-letter.mp4?raw=true)** · [Walkthrough](examples/last-letter/README.en.md) · [English SRT](skills/dramake/assets/examples/last-letter/last-letter.en.srt) · [Chinese SRT](skills/dramake/assets/examples/last-letter/last-letter.zh.srt) · [Edit Timeline](skills/dramake/assets/examples/last-letter/edit-timeline.csv)

An 8-second, 3-shot portrait short film bundled directly inside the skill package so you can test `check_export.py`, PySceneDetect hard-cut diffing, `render_roughcut.py`, and editable subtitle handoff offline right after cloning.

<a id="quick-start"></a>

## One-Minute Quick Start

Install the full skill (or pick any focused modular sub-skill below):

```bash
# English entrypoint (or --skill dramake for the Chinese-default full skill)
npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en

# Or install the full bilingual director skill
npx skills add xixihhhh/ai-short-drama-skill --skill dramake
```

Then give your story directly to the agent:

```text
Use Dramake to turn the story below into a 90-second live-action family short.
Check that a cold viewer can understand the story before producing the script,
character/prop canon, spatial blocking, storyboard, model/cost route, dubbing plan,
and QA criteria. Deliver 9:16 for Douyin at 720p. Do not generate a dependent block
until its parent passes narrative, identity, physics, and audio review.
```

You can also enter at any single stage: novel adaptation, story diagnosis, static-dialogue repair, voice unification, rough-cut preview, scene-cut verification, or repairing one failed shot.

<a id="modular-skills"></a>

## Modular 10-Skill Pack & Agent Compatibility

Install either the all-in-one `dramake` / `dramake-en` skill or compose lightweight, single-responsibility sub-skills on demand:

| Skill | Focus | Install |
|---|---|---|
| [`dramake`](skills/dramake/SKILL.md) | Full director pipeline (Chinese default + `SKILL.en.md` mirror) | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake` |
| [`dramake-en`](skills/dramake-en/SKILL.md) | English-default entrypoint for the full Dramake pipeline | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en` |
| [`dramake-novel-adapt`](skills/dramake-novel-adapt/SKILL.md) | Novel / web-fiction IP / outline → episode beats, hooks & series memory | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-novel-adapt` |
| [`dramake-character-bible`](skills/dramake-character-bible/SKILL.md) | Consistent character, recurring-prop, voice bibles & reference graph | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-character-bible` |
| [`dramake-storyboard`](skills/dramake-storyboard/SKILL.md) | Dual-timescale block manifest, spatial blocking, shot plan & prompt compiler | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-storyboard` |
| [`dramake-seedance25`](skills/dramake-seedance25/SKILL.md) | Seedance 2.5 multimodal ref, 15–30s sync-audio dialogue & edit/extend routing | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-seedance25` |
| [`dramake-wan3`](skills/dramake-wan3/SKILL.md) | Wan 3.0 / 3.0 Prime 20–30s long block & R2V multi-speaker dialogue routing | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-wan3` |
| [`dramake-minimax-h3`](skills/dramake-minimax-h3/SKILL.md) | MiniMax H3 / H3 Max high-motion hero inserts & first/last-frame bridges | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-minimax-h3` |
| [`dramake-anti-slop-review`](skills/dramake-anti-slop-review/SKILL.md) | Four-gate QA: physics, continuity, comedy legibility & clean-deliverable check | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-anti-slop-review` |
| [`dramake-delivery-qa`](skills/dramake-delivery-qa/SKILL.md) | Export preflight, scene-cut diff, rough-cut/EDL/Jianying & `shot-manifest.json` | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-delivery-qa` |

### Install Across Agent Clients

| Agent / Client | Native Distribution Manifest | How to Install |
|---|---|---|
| **OpenAI Codex** | Standard `skills/*/SKILL.md` | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en` |
| **Claude Code** | [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) | Add marketplace `xixihhhh/ai-short-drama-skill` or copy `skills/*` into `.claude/skills/` |
| **OpenClaw / ClawHub** | [`.clawhub/manifest.json`](.clawhub/manifest.json) | Install via ClawHub manifest or copy `skills/*` into your OpenClaw skills directory |
| **WorkBuddy & Other Clients** | Bundled [`dist/dramake.skill`](dist/dramake.skill?raw=true) | Download `dist/dramake.skill` or import the `skills/dramake` folder directly |

Skill compatibility does not automatically provide a paid video backend. The agent connects to whichever website, API, MCP server, or local model you choose; Dramake provides direction, state, routing, budgeting, QA, and delivery tooling.

<a id="v1-toolchain"></a>

## What's New in v1.0.0: Offline Production & Delivery Toolchain

Every script below runs locally with Python 3 (plus FFmpeg/ffprobe for video inspection/rendering) and **zero required cloud API keys**:

| Tool | Purpose | Example Command |
|---|---|---|
| **`init_project.py`** | Scaffolds scope-matched templates (`script`, `pack`, `full`), separates clean `deliverables/` from internal `qa/` (`--clean-deliverable`), and strips internal QA/self-check tables from deliverable scripts (`--clean-script`) | `python3 scripts/init_project.py my-drama --scope pack --lang en --clean-deliverable` |
| **`estimate_cost.py`** | Computes expected and capped request counts and spend from `cost-plan.csv` before any paid API call | `python3 scripts/estimate_cost.py skills/dramake/assets/templates/cost-plan.csv` |
| **`render_roughcut.py`** | Builds an offline rough-cut preview MP4, interactive HTML storyboard review board, CMX 3600 EDL, Jianying draft (`draft_content.json`), and unified `shot-manifest.json` (`schema_version: "1.0"`) | `python3 scripts/render_roughcut.py --timeline edit-timeline.csv --out-dir dist-review/` |
| **`validate_plan.py`** | Cross-file validator across all 13 CSV manifests plus `--delivery` local media, accepted-range, speed, paired-dissolve, and `output_sha256` verification | `python3 scripts/validate_plan.py --delivery --timeline edit-timeline.csv --jobs generation-jobs.csv --candidates candidate-scorecard.csv` |
| **`check_export.py`** | Pre-release export gate verifying display orientation (rotation + SAR), required audio, UTF-8 SRT timing, and PySceneDetect hard-cut diff against `edit-timeline.csv` | `python3 skills/dramake/scripts/check_export.py final.mp4 --layout portrait --require-audio --srt final.en.srt --scene-list scenes.csv --edit-timeline edit-timeline.csv` |
| **`reference_frames.py`** | Generates paged, per-cell timecoded 12-frame review sheets through the final frame and extracts exact decoded tail frames | `python3 skills/dramake/scripts/reference_frames.py sheets clip.mp4 review.jpg` |

## How It Differs from Similar Tools

| Common alternative | Typical result | Dramake difference |
|---|---|---|
| **Video prompt library** | Single-shot prompts with no film-level memory | Tracks story, character knowledge, wardrobe, props, action phase, voice, and audio boundaries |
| **One-click text-to-video site** | Vendor picks model, price, and retry behavior | Provider-neutral; model, surface, quality tier, and spend authorization stay separate |
| **Shot-by-shot 5s batching** | Dozens of fragments pasted into a clip pile | Separates long `generation_block` (8–30s) from short `edit_beat` (2–8s) |
| **Face-only consistency** | Similar face while coat, phone, props, and voice drift | Long-term canon + accepted transient state + one authoritative reference per dimension |
| **Generate everything in parallel** | A broken parent silently contaminates every child | Parallelizes independent prep only; dependent blocks unlock after inspected parent acceptance |
| **Visual-polish-only review** | Crisp frames with unreadable plot and broken sound | Four independent gates: narrative, identity/style, physics/continuity, and audio |
| **"Premium" as blank check** | Unbounded retries and runaway spend | Quality never implies spend permission; budgets, uploads, and retry caps require explicit approval |

<a id="workflow"></a>

## From Text to Final Cut

| Stage | What Dramake does | Acceptance gate |
|---|---|---|
| **01 Story** | Extracts protagonist, desire, obstacle, escalation, plant, and reversal | A cold viewer can state goal, active choice, and outcome |
| **02 Memory & Canon** | Locks characters, wardrobes, recurring props, text plates, voices, and series facts | One authority per dimension; no timeline or knowledge conflict |
| **03 Space & Direction** | Designs location anchors, blocking paths, directorial intention, value turn, beats, and camera | Every action has a reachable path; every shot answers "why?" |
| **04 Capability Routing** | Verifies live schemas and routes blocks across Wan 3, Seedance 2.5, MiniMax H3, Kling 3 Omni, or local models | Quality tier and spend authorization remain separate |
| **05 Idempotent Execution** | Submits, polls, recovers `unknown` timeouts, and logs candidate lineage with `idempotency_key` | No duplicate spend; every clip traces back to its exact request |
| **06 Anti-Slop QA** | Inspects paged contact sheets, slow-motion physics, muted comedy legibility, and ASR/A-B audio | Dependent blocks unlock only after direct evidence acceptance |
| **07 Rough Cut & Delivery** | Validates `--delivery`, exports rough cut / HTML board / EDL / Jianying / `shot-manifest.json`, runs `check_export.py` | Picture, story, audio, cuts, and captions pass technical and cold-viewer gates |

<a id="model-routing"></a>

## Model Routing Without Platform Lock-In

Always verify live duration limits, reference caps, native audio switches, resolutions, prices, and retention policies on your active surface before paying. This table is a capability-first starting point, not a permanent ranking.

| Model family | Best starting role | Key constraints & watch-outs |
|---|---|---|
| **Wan 3 / 3.0 Prime** | 20–30s multi-beat narrative blocks, R2V multi-speaker native dialogue, 720p/1080p economy & balanced runs | R2V vs first/last-frame exclusivity; input video consumes 30s budget; inspect late-block drift |
| **Seedance 2.5** | High-value 15–30s multimodal dialogue, voice-reference continuity, and surgical `edit`/`extend` repairs | Assign one duty per reference to prevent overload; suppress non-diegetic BGM |
| **Seedance 2.0 / Fast** | 4–15s balanced transitions/dialogue (`2.0`) and low-cost previews/alternates (`2.0 Fast`) | More external seams in long films; never waive final QA on Fast takes |
| **MiniMax H3 / H3 Max** | 4–15s high-motion hero inserts, impact peaks, selective up-to-2K shots, and tight first/last-frame bridges | Concentrate on hero moments instead of ordinary coverage |
| **Kling 3 Omni** | 5–15s element binding, internally choreographed multi-shot clips, and keyframe bridges | Live aggregator schemas vary; limit sub-shot load and verify internal cuts |
| **LTX-2.5 (Self-Hosted)** | Local first-frame audiovisual I2V trial (LTX-2.x Community License) | Run a single-shot A/B trial and log VRAM, latency, and speaker/mouth lock before batching |
| **KittenTTS 2 Mini (CPU)** | Zero-cloud CPU narration trials across 16 languages (French, German, Japanese, etc.) | Use int4 weights on an isolated narration stem; pick a separate model for Mandarin |

Starter non-secret model cards: [`model-card.wan3.example.yaml`](skills/dramake/assets/templates/model-card.wan3.example.yaml) · [`model-card.seedance25.example.yaml`](skills/dramake/assets/templates/model-card.seedance25.example.yaml).

<a id="ecosystem"></a>

## Ecosystem Flywheel & MCP Bridges

Dramake pairs directly with sibling open-source tools and local FFmpeg workflows via [`mcp-bridges.md`](skills/dramake/references/en/mcp-bridges.md) and the unified `shot-manifest.json` (`schema_version: "1.0"`):

- **[ClipForge (`clipforge-mcp`)](https://github.com/xixihhhh/clipforge)** — Turn Dramake's product/brand storyboards and locked product imagery into keyless stock + TTS + FFmpeg commerce shorts or rapid A/B variants.
- **[HotClip (`hotclip-mcp`)](https://github.com/xixihhhh/hotclip)** — Feed finished Dramake episodes into local ASR transcription (SenseVoice / Paraformer / FireRedASR / Qwen3-ASR), AI highlight slicing, 9:16 reframing, and editable bilingual SRT export.
- **`ffmpeg-skill` & NLEs** — Hand `shot-manifest.json`, CMX 3600 EDL, and Jianying drafts into local FFmpeg mastering (`-16 LUFS`, J/L cut stem mixing, dual-aspect exports), Jianying, OpenCut, or DaVinci Resolve.

## Examples (6 Runnable Manifests & Media Packs)

| Example | What it demonstrates |
|---|---|
| [*The Last Letter*](examples/last-letter/README.en.md) | Bundled 8s 9:16 film, storyboard, bilingual SRTs, PySceneDetect hard-cut diff & OpenCut/HotClip handoff |
| [Reviewed Edit Handoff](examples/edit-handoff/README.en.md) | 36s local media verification (`--delivery`), `output_sha256`, paged timecoded reference sheets & tail extraction |
| [90s Live-Action Family Drama](examples/live-action-90s/README.en.md) | Human performance, causal turns, dialogue routing & spend budgeting |
| [90s Pet-Led Standalone](examples/standalone-90s/README.en.md) | Live-action realism, species-authentic behavior & contact physics |
| [Anthology Episode](examples/anthology-episode/README.en.md) | Recurring cast and world rules with per-episode payoff |
| [Serialized Drama](examples/serialized-episode/README.en.md) | Cross-episode relationship, character knowledge, prop & season state |

Manifest-only examples never pass off unreviewed model output as a finished film.

<a id="docs"></a>

## Documentation & Local Validation

| Entry | Purpose |
|---|---|
| [English Skill](skills/dramake/SKILL.en.md) · [中文主 Skill](skills/dramake/SKILL.md) | Full workflow, 10 iron rules, and trigger spec |
| [Directing, camera & pacing](skills/dramake/references/en/directing-camera-and-pacing.md) | Directorial intention, camera contracts, internal cuts & pacing curves |
| [Comedy & animated performance](skills/dramake/references/en/comedy-and-animated-performance.md) | Macro reversal, muted gag legibility, reaction holds & hybrid acting |
| [Identity, voice & prop locks](skills/dramake/references/en/identity-voice-and-reference-locks.md) · [Prop Bible](skills/dramake/assets/templates/en/prop-bible.md) | Character, wardrobe, recurring props, post text plates & reference authority |
| [Spatial blocking](skills/dramake/references/en/spatial-blocking-and-world-state.md) · [Series memory](skills/dramake/references/en/series-memory-and-source-adaptation.md) | Location anchors, reflection/giant scale, long-source slicing & character knowledge |
| [Model routing](skills/dramake/references/en/model-router.md) · [Spend authorization](skills/dramake/references/en/authorization-and-batch.md) | Runtime schema resolver, replaceable model cards, caps & stop boundaries |
| [Physics & failure modes](skills/dramake/references/en/physics-and-failure-modes.md) · [QA & repair](skills/dramake/references/en/qa-and-repair.md) | Contact physics, motion vectors, blind candidate scoring & minimal repair |
| [Job recovery](skills/dramake/references/en/production-operations-and-recovery.md) · [Editing & release](skills/dramake/references/en/editing-delivery-and-release.md) | Idempotency keys, timeout recovery, editable delivery & export preflight |
| [MCP bridges & `shot-manifest.json`](skills/dramake/references/en/mcp-bridges.md) | `clipforge-mcp`, `hotclip-mcp`, `ffmpeg-skill` configs & v1.0 schema |
| [Tested observations](benchmarks/tested-observations.en.md) · [Validation report](evals/benchmark-report.en.md) | Dated observations (through Dec 2026), 30 eval cases & evidence boundaries |

<details>
<summary><strong>Local validation commands (matches GitHub Actions CI)</strong></summary>

```bash
python3 scripts/validate_plan.py \
  --continuity skills/dramake/assets/templates/continuity-ledger.csv \
  --block-manifest skills/dramake/assets/templates/block-manifest.csv \
  --shot-plan skills/dramake/assets/templates/shot-plan.csv \
  --voice-bible skills/dramake/assets/templates/voice-bible.csv \
  --audio-continuity skills/dramake/assets/templates/audio-continuity.csv \
  --cost skills/dramake/assets/templates/cost-plan.csv \
  --coverage skills/dramake/assets/templates/coverage-plan.csv \
  --spend skills/dramake/assets/templates/spend-ledger.csv \
  --jobs skills/dramake/assets/templates/generation-jobs.csv \
  --spatial skills/dramake/assets/templates/spatial-plan.csv \
  --story-memory skills/dramake/assets/templates/story-memory.csv \
  --candidates skills/dramake/assets/templates/candidate-scorecard.csv \
  --timeline skills/dramake/assets/templates/edit-timeline.csv

python3 -m unittest discover -s tests -v
python3 scripts/check_bilingual.py
python3 scripts/package_skill.py --verify
```

</details>

## Install, Contribute & License

- Download the packaged skill from [this branch](dist/dramake.skill?raw=true) or [tagged releases](https://github.com/xixihhhh/ai-short-drama-skill/releases).
- Report generation failures or model compatibility notes in [Issues](https://github.com/xixihhhh/ai-short-drama-skill/issues).
- Read [Contributing](CONTRIBUTING.en.md) · [Changelog](CHANGELOG.en.md) · [Citation](CITATION.cff).
- Licensed under [MIT](LICENSE).

<div align="center">

**Start from text. Accept with evidence. Turn clips into a film.**

</div>
