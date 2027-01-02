<!-- Open AI Video Suite -->
> For AI Agents: read [install.md](install.md)

<div align="center">

**[Hub](https://xixihhhh.github.io/) · [HotClip](https://github.com/xixihhhh/hotclip) · **Dramake** · [ClipForge](https://github.com/xixihhhh/clipforge)** — *Open AI Video Suite*

<p>
  <img src="docs/brand/icon.svg" alt="Dramake" width="64" height="64">
</p>

# Dramake

**[15-second continuity lab · Give the silver key to the wrong character](https://xixihhhh.github.io/ai-short-drama-skill/continuity-lab.html)** · **[Interactive Animatic Lab · Play & export offline beatboards](https://xixihhhh.github.io/ai-short-drama-skill/animatic-lab.html)**

### Check the story across episodes before generating video

A provider-neutral Agent Skill pack and zero-dependency local MCP server. Check scripts and storyboards offline, then build a rough-cut prototype from your footage or bundled media. Generating new shots takes your own model or provider account. Review the final picture and sound separately.

**[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md)**

**[Live Demo](https://xixihhhh.github.io/ai-short-drama-skill/)** · [30s Try](#quick-try) · [Install](#quick-start) · [12 Skills](#modular-skills) · [MCP & Toolchain](#toolchain) · [6 Packs](#examples) · [Evaluation](docs/evaluation.md) · [Ecosystem](#ecosystem)

<p>
  <a href="https://github.com/xixihhhh/ai-short-drama-skill/actions/workflows/ci.yml"><img src="https://github.com/xixihhhh/ai-short-drama-skill/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/xixihhhh/ai-short-drama-skill/releases/latest"><img src="https://img.shields.io/github/v/release/xixihhhh/ai-short-drama-skill?style=flat-square&amp;color=7c3aed" alt="Release"></a>
  <a href="skills/dramake/SKILL.en.md"><img src="https://img.shields.io/badge/Skill-v1.7.1-2563eb?style=flat-square" alt="Skill v1.7.1"></a>
  <a href="mcp/README.md"><img src="https://img.shields.io/badge/MCP-9_Tools_Zero--Dep-14b8a6?style=flat-square" alt="MCP 9 Tools Zero-Dep"></a>
  <a href="skills.sh.json"><img src="https://img.shields.io/badge/skills.sh-dramake-6366f1?style=flat-square" alt="skills.sh"></a>
  <a href="https://xixihhhh.github.io/ai-short-drama-skill/"><img src="https://img.shields.io/badge/Live_Demo-GitHub_Pages-10b981?style=flat-square" alt="Live Demo"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111827?style=flat-square" alt="MIT License"></a>
</p>

<br>

<a href="https://xixihhhh.github.io/ai-short-drama-skill/"><img src="assets/dramake-cover.en.svg" alt="Dramake connects text, screenplay, storyboard, AI video generation, dubbing, editing, and QA" width="100%"></a>

<br><br>

<a href="https://xixihhhh.github.io/ai-short-drama-skill/#sample"><img src="assets/last-letter-preview.gif" alt="The Last Letter — 8s 9:16 bundled AI short film animated preview" width="520"></a>

**[Watch HD with Sound on Live Demo](https://xixihhhh.github.io/ai-short-drama-skill/#sample)** · **[Download MP4 (8s, 9:16)](examples/last-letter/media/last-letter.mp4?raw=true)** · [Walkthrough](examples/last-letter/README.en.md) · [English SRT](skills/dramake/assets/examples/last-letter/last-letter.en.srt) · [Chinese SRT](skills/dramake/assets/examples/last-letter/last-letter.zh.srt)

</div>

> Dramake is not a prompt pile. It puts story, character/prop canon, spatial blocking, model routing, sound, spend control, anti-slop QA, and NLE delivery into one traceable production line—so the result feels like a film instead of a pile of unrelated clips.

Built for **Claude Code**, **OpenAI Codex**, **Cursor**, **OpenClaw**, **WorkBuddy**, and any client supporting `SKILL.md` / Agent Skills or MCP stdio servers. Works for Douyin, Hongguo Short Drama, TikTok, YouTube Shorts, WeChat Channels, Kuaishou, and Bilibili across live action, standalone shorts, anthology episodes, serialized drama, pets, anthropomorphic fantasy, animation/motion comics, UGC, and branded narratives. The user always chooses the execution platform, API, MCP server, and model surface.

[Review fourteen active storyboard presets](skills/dramake/references/en/model-storyboards.md) for HappyWan (Wan 4.0, 45s/70 refs), Seedance 2.6 / Flash, MAGI-2 (Apache-2.0) / MAGI-2.5, Meta Muse Video 2, Veo 3.1, Vidu Q3, Lightricks LTX-2.5 Fast / Pro, LTX-2, Wan 3.0, Kling 4.5, and MiniMax H3 (all tagged with `license_tier` + `provenance_disclosure`, plus automatic retired-Sora interception). [Repair a continuity error](skills/dramake/references/en/episode-continuity.md#review-and-apply-a-patch) on a copy and recheck it offline.

### Zero-Upload Playgrounds & Unified Video Suite

Try the entire Open AI Video Suite right in your browser — zero uploads, zero API keys:

| Tool / Lab | What You Can Try Instantly |
|---|---|
| **[CutStudio](https://xixihhhh.github.io/cutstudio/)** | Unified AI video production hub connecting Drama, Clipping, Commerce & NLE tools |
| **[BeatDeck](https://xixihhhh.github.io/beatdeck/)** | Zero-code beat-synced kinetic video engine right in the browser |
| **[CutBridge Inspector](https://xixihhhh.github.io/cutbridge/inspector.html)** | Zero-upload OTIO / FCPXML / Premiere / Jianying timeline diagnostics |
| **[MCPTape SkillGate](https://xixihhhh.github.io/mcptape/skill-audit.html)** | Browser-side Skill & MCP security + annotations audit gate |
| **[ClipForge Visual Gallery](https://xixihhhh.github.io/clipforge/gallery.html)** | Interactive 10 kinetic e-commerce overlay cards & platform safe-zone lab |
| **[HotClip Review Challenge](https://xixihhhh.github.io/hotclip/review-challenge.html?lang=en)** | 15-second cut-locked caption review lab with real MP4 comparison |

<a id="quick-try"></a>

## 30-Second Offline Try (Zero API Keys)

No cloud API keys or paid credits required—just Python 3 + FFmpeg. Edit one line of dialogue in [`examples/quick-try/subtitles.srt`](examples/quick-try/subtitles.srt) or shift a cut point in [`examples/quick-try/edit-timeline.csv`](examples/quick-try/edit-timeline.csv), then run:

```bash
python3 scripts/render_roughcut.py \
  --timeline examples/quick-try/edit-timeline.csv \
  --out-dir /tmp/dramake-try
```

Open `/tmp/dramake-try/storyboard.html` in your browser to inspect:
- **9:16 Phone-Frame Player** playing the rendered `roughcut.mp4` offline with live synced subtitles;
- **Platform Safe-Zone Overlays** (`Douyin` / `TikTok` / `Reels` / `Shorts`) to verify captions and faces stay clear of UI chrome;
- **One-Click "Copy Revision Prompt for Agent"** that turns your per-shot flags and director notes into an exact repair prompt;
- Ready-to-open `edit.edl`, `jianying/` draft, and unified cross-repo `shot-manifest.json` (`schema_version: "1.0"`).

See [`examples/quick-try/README.en.md`](examples/quick-try/README.en.md) for the full 30-second walkthrough.

**[Check continuity across episodes](skills/dramake/references/en/episode-continuity.md)** · Track costumes, wounds, props and speakers. The rough cut also includes `dialogues.v1.json` for RevCut and CutBridge. A line crossing a cut keeps one ID.

<a id="quick-start"></a>

## One-Minute Quick Start & Multi-Agent Install

| Client / Ecosystem | Native Manifest | One-Line Install / Launch |
|---|---|---|
| **Universal (`skills.sh`)** | [`skills.sh.json`](skills.sh.json) | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en` |
| **Claude Code** | [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) + [`plugin.json`](.claude-plugin/plugin.json) | `/plugin marketplace add xixihhhh/ai-short-drama-skill` then `/plugin install dramake@dramake` |
| **OpenAI Codex** | [`.agents/plugins/marketplace.json`](.agents/plugins/marketplace.json) + [`.codex-plugin/plugin.json`](.codex-plugin/plugin.json) | `codex plugin add xixihhhh/ai-short-drama-skill` |
| **Cursor** | [`.cursor-plugin/marketplace.json`](.cursor-plugin/marketplace.json) + [`plugin.json`](.cursor-plugin/plugin.json) | `/add-plugin xixihhhh/ai-short-drama-skill` |
| **OpenClaw / ClawHub** | [`.clawhub/manifest.json`](.clawhub/manifest.json) | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake` |
| **Local MCP (`dramake-mcp`)** | [`mcp/server.json`](mcp/server.json) + [`mcp/dramake_mcp.py`](mcp/dramake_mcp.py) | `python3 mcp/dramake_mcp.py` (stdio JSON-RPC 2.0, zero external packages) |
| **WorkBuddy / Offline** | [`dist/dramake.skill`](dist/dramake.skill?raw=true) · [`plugin.json`](plugin.json) | Download `dist/dramake.skill` (< 300 KB) or import `skills/dramake/` |

Full setup & troubleshooting guide for agents: **[`install.md`](install.md)**.

### 1-Minute Copy-Paste Brief

Paste directly into your agent right after installing:

```text
Use Dramake to turn the story below into a 90-second live-action family short.
Check that a cold viewer can understand the story before producing the script,
character/prop canon, spatial blocking, storyboard, model/cost route, dubbing plan,
and QA criteria. Deliver 9:16 for Douyin at 720p. Do not generate a dependent block
until its parent passes narrative, identity, physics, and audio review.
```

You can also enter at any single stage: novel adaptation, story diagnosis, static-dialogue repair, voice unification, rough-cut preview, scene-cut verification, or repairing one failed shot.

<a id="modular-skills"></a>

## Modular 12-Skill Pack

Install the full `dramake` / `dramake-en` pack or install any of the 11 **self-contained, standalone** modular sub-skills independently (zero broken relative links when installed solo):

| Skill | Focus | Standalone Install |
|---|---|---|
| [`dramake`](skills/dramake/SKILL.md) | Full director pipeline (Chinese default + `SKILL.en.md` + 24 refs + scripts) | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake` |
| [`dramake-en`](skills/dramake-en/SKILL.md) | English-default standalone entrypoint for the full Dramake pipeline | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en` |
| [`dramake-novel-adapt`](skills/dramake-novel-adapt/SKILL.md) | Novel / web-fiction IP / outline → episode beats, hooks & series memory | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-novel-adapt` |
| [`dramake-character-bible`](skills/dramake-character-bible/SKILL.md) | Consistent character, recurring-prop, voice bibles & reference graph | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-character-bible` |
| [`dramake-storyboard`](skills/dramake-storyboard/SKILL.md) | Dual-timescale block manifest, spatial blocking, shot plan & prompt compiler | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-storyboard` |
| [`dramake-seedance25`](skills/dramake-seedance25/SKILL.md) | Seedance 2.5 multimodal ref, 15–30s sync-audio dialogue & edit/extend routing | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-seedance25` |
| [`dramake-wan3`](skills/dramake-wan3/SKILL.md) | HappyWan (Wan 4.0, 2–45s / 70 refs / 30+ dialects) & Wan 3.0 / 3.0 Prime long-block R2V routing | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-wan3` |
| [`dramake-minimax-h3`](skills/dramake-minimax-h3/SKILL.md) | MiniMax H3 / H3 Max high-motion hero inserts & first/last-frame bridges | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-minimax-h3` |
| [`dramake-magi2`](skills/dramake-magi2/SKILL.md) | Sand.ai MAGI-2 (482B MoE, 20 refs) & MAGI-2.5 (70 refs, `video_edit`/`video_extend`) 1080p 25fps multi-cut routing | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-magi2` |
| [`dramake-muse2`](skills/dramake-muse2/SKILL.md) | Meta Muse Video 2 4–30s dialogue directing, `continue-video` & native 720p upscale guard | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-muse2` |
| [`dramake-anti-slop-review`](skills/dramake-anti-slop-review/SKILL.md) | Four-gate QA: physics, continuity, comedy legibility & clean-deliverable check | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-anti-slop-review` |
| [`dramake-delivery-qa`](skills/dramake-delivery-qa/SKILL.md) | Export preflight, scene-cut diff, rough-cut/EDL/Jianying & `shot-manifest.json` | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-delivery-qa` |

Skill compatibility never locks you into one paid backend. Your agent connects to whichever website, API, MCP server, or local model you choose.

<a id="toolchain"></a>

## Offline Production Toolchain & Zero-Dep MCP Server

Every script runs locally with Python 3 stdlib (plus FFmpeg/ffprobe for video inspection/rendering) and **zero cloud API keys**. All 9 tools are also exposed over standard stdio JSON-RPC 2.0 by **[`dramake-mcp`](mcp/README.md)** (`python3 mcp/dramake_mcp.py`, zero pip packages):

| CLI Script & MCP Tool | Purpose | Runnable Command |
|---|---|---|
| **`init_project.py`** · `init_project` | Scaffolds scope-matched templates (`script`, `pack`, `full`), separates `deliverables/` from internal `qa/`, and strips QA tables (`--clean-script`) | `python3 scripts/init_project.py my-drama --scope pack --lang en --clean-deliverable` |
| **`validate_plan.py`** · `validate_plan` | Cross-file validator across all 13 CSV manifests plus `--delivery` local media, accepted-range, speed, paired-dissolve, and `output_sha256` verification | `python3 scripts/validate_plan.py --delivery --timeline skills/dramake/assets/examples/edit-handoff/edit-timeline.csv --jobs skills/dramake/assets/examples/edit-handoff/generation-jobs.csv --candidates skills/dramake/assets/examples/edit-handoff/candidate-scorecard.csv` |
| **`validate_plan.py`** · `validate_plan` | Compile timed prompts and check shot limits. | `python3 scripts/validate_plan.py --model-shots skills/dramake/assets/examples/model-shots.json --report-json -` |
| **`validate_plan.py`** · `continuity_patch` | Propose field edits for a single shot. The broken sample exits 1. | `python3 scripts/validate_plan.py --continuity-bible skills/dramake/assets/examples/continuity-conflicts.json --continuity-patch output/repair.json` |
| **`estimate_cost.py`** · `estimate_cost` | Computes best, expected, and capped request counts and spend from `cost-plan.csv` before any paid call | `python3 scripts/estimate_cost.py skills/dramake/assets/templates/cost-plan.csv` |
| **`render_roughcut.py`** · `render_roughcut` | One-shot `--out-dir` builder producing `roughcut.mp4`, offline phone-frame `storyboard.html` (safe zones + Agent revision prompt), `edit.edl`, `jianying/`, and unified `shot-manifest.json` v1.0 | `python3 scripts/render_roughcut.py --timeline examples/quick-try/edit-timeline.csv --out-dir /tmp/dramake-try` |
| **`check_export.py`** · `check_export` | Pre-release export gate verifying display orientation (rotation + SAR), required audio, UTF-8 SRT timing, and PySceneDetect hard-cut diff | `python3 scripts/check_export.py examples/last-letter/media/last-letter.mp4 --layout portrait --require-audio --srt skills/dramake/assets/examples/last-letter/last-letter.en.srt --scene-list skills/dramake/assets/examples/last-letter/scenes.csv --edit-timeline skills/dramake/assets/examples/last-letter/edit-timeline.csv` |
| **`reference_frames.py`** · `reference_frames` | Generates paged, per-cell timecoded 12-frame review sheets through the final frame and extracts exact decoded tail frames | `python3 scripts/reference_frames.py sheets skills/dramake/assets/examples/edit-handoff/reference.mp4 /tmp/review.jpg` |
| **`animatic_builder.py`** · `build_animatic_preview` | Builds a zero-CDN single-file offline HTML5 interactive beatboard with SVG framing/camera arrows, synced dialogues, Hook-3s score, cliffhanger check, pacing curve heatmap, and cast share | `python3 scripts/animatic_builder.py output/shot-manifest.json --dialogues output/dialogues.v1.json --output /tmp/animatic.html` |
| **`budget_router.py`** · `optimize_episode_budget` | Tier-routes 10–80 shot episodes across 14 active video models (HappyWan / Wan 4.0 up to 45s, Seedance 2.6/Flash, MAGI-2 Apache-2.0/2.5, Meta Muse Video 2, Veo 3.1, Vidu Q3, Lightricks LTX-2.5 Fast/Pro & LTX-2, Wan 3.0, Kling 4.5, MiniMax H3) and local stock using user-configurable reference rates (`--rates`), supports `--commercial-safe-only` (`commercial-api` / `open-weights-apache2` only), routes >30s–45s dialogue one-takes without splitting, blocks retired Sora IDs, auto-splits over-limit shots to exact sums, and exports ClipForge/MuxGate/NodeReel bundles with official provider Model IDs and `license_tier` metadata | `python3 scripts/budget_router.py examples/live-action-90s/shot-plan.csv --strategy balanced --commercial-safe-only --output-bundle-dir /tmp/budget-bundle` |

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
| **07 Rough Cut & Delivery** | Validates `--delivery`, exports rough cut / phone-frame board / EDL / Jianying / `shot-manifest.json`, runs `check_export.py` | Picture, story, audio, cuts, and captions pass technical and cold-viewer gates |

<a id="model-routing"></a>

## Model Routing Without Platform Lock-In

Always verify live duration limits, reference caps, native audio switches, resolutions, prices, and retention policies on your active surface before paying.

| Model family | Best starting role | Key constraints & watch-outs |
|---|---|---|
| **HappyWan (Wan 4.0)** | Single-pass **2–45s** long-take dialogue (`happywan` / `alibaba/happywan` / `alibaba/happy-wan/text-to-video`), 30+ languages & dialects, 70 refs (50/10/10) & `video_edit`/`video_extend` | `480p/720p/1080p` @ 24fps, 25k-char prompt; ideal for >30s–45s one-takes without splitting; map surface IDs cleanly |
| **Seedance 2.6 / Flash** | Flagship 4–30s multimodal dialogue (`doubao-seedance-2-6-261215`) and fast rehearsal/B-roll (`doubao-seedance-2-6-flash-261215`) | Single-duty references (up to 30 img / 10 vid / 10 aud); use `adaptive` in frame modes; suppress random BGM |
| **MAGI-2 / MAGI-2.5** | 4–30s native 1080p 25fps multi-cut scenes (`[0-4s] ...`); MAGI-2.5 adds 70 refs (50/10/10) + `video_edit`/`video_extend` | MAGI-2 caps combined refs at 20 (44.1kHz stereo); conform 25fps explicitly when intercutting with 24fps |
| **Meta Muse Video 2** | High-value 4–30s dialogue acting (`meta/muse-video-2`), quoted-timecode speech, 20 images & `continue-video` | **Native 720p 24fps only** (external upscale required for 1080p/4K); `$0.08/s` configurable reference tier |
| **Veo 3.1 / Vidu Q3** | Veo 3.1 (`google/veo-3.1`) cinematic hero shots & keyframes; Vidu Q3 (`vidu/vidu-q3`) 1–16s multi-image cast lock (`zh`/`en`/`ja`) | Veo 3.1 enforces strict discrete **4 / 6 / 8s** slots; Vidu Q3 splits >16s scenes with carried exit state |
| **Wan 3.0 / Kling 4.5 / MiniMax H3** | Wan 3.0 (`wan3.0-video`) 5–30s R2V long blocks; Kling 4.5 10–45s extended action; MiniMax H3 2–15s contact inserts | Wan R2V vs frame-lock exclusivity (30s input+output cap); MiniMax H3 4s standard minimum |
| **LTX-2.5 Fast / Pro** | Fast: **2–20s**, up to **1440p** native multi-shot cuts + sync audio + Audio-to-Video (`a2v`); Pro: **2–10s**, 720p/1080p **DFR fine-face & short-text** (`fal-ai/ltx-2.5/text-to-video/fast|pro`) | `open-weights-community` (Lightricks LTX Community License); pass `--commercial-safe-only` in `budget_router.py` for zero-ambiguity commercial ad / overseas drama routing |
| **LTX-2 (Open Weights DiT)** | Local/low-cost single-pass 4K 50fps audiovisual DiT (`fal-ai/ltx-2/text-to-video/fast`, ComfyUI-friendly) | `open-weights-community`; `$0.00/s` local default (override via `--rates` for cloud); benchmark VRAM & lip-sync on one shot before batching |
| **Retired Guard: OpenAI Sora** | `sora` / `sora-2` / `sora-2-pro` (OpenAI Sora API shut down 2026-09-24) | Blocked automatically by validator & budget router with active replacements (`seedance-2.6`, `muse-video-2`, `magi-2`, `magi-2.5`, `veo-3.1`) |

Starter non-secret model cards: [`model-card.wan3.example.yaml`](skills/dramake/assets/templates/model-card.wan3.example.yaml) · [`model-card.seedance25.example.yaml`](skills/dramake/assets/templates/model-card.seedance25.example.yaml).

<a id="ecosystem"></a>

## Ecosystem Flywheel & Three-Repo MCP Matrix

Dramake completes the **Open AI Video Suite** three-repo MCP triangle—connecting cleanly through the unified **`shot-manifest.json` v1.0** contract (`tracks[]` with `{id, kind, label}`, visual-only `shots[]` with `media_kind`, separate `audio_events[]`, and `extensions.dramake`). See [`mcp/README.md`](mcp/README.md) & [`mcp-bridges.md`](skills/dramake/references/en/mcp-bridges.md):

| Suite Repo | MCP Server | Launch Command | Role in the Flywheel |
|---|---|---|---|
| **Dramake** (this repo) | **[`dramake-mcp`](mcp/README.md)** ([`server.json`](mcp/server.json)) | `python3 mcp/dramake_mcp.py` | Zero-dep 9-tool local server: scaffolding, 13-CSV/`--delivery` QA, playable animatic beatboards, multi-model budget routing, rough-cut/phone-frame/Jianying/EDL & `shot-manifest.json` v1.0 |
| **[ClipForge](https://github.com/xixihhhh/clipforge)** | `clipforge-mcp v0.3.2` | `npx -y --package https://github.com/xixihhhh/clipforge/releases/download/v0.13.2/clipforge-mcp-0.3.2.tgz clipforge-mcp` | Keyless stock/TTS synthesis, locked-product commerce narratives, captions & N×M A/B variant matrices |
| **[HotClip](https://github.com/xixihhhh/hotclip)** | `hotclip-mcp v0.39.0` | `npx -y https://github.com/xixihhhh/hotclip/releases/download/v0.39.0/hotclip-mcp-0.39.0.tgz` | Local ASR transcription, highlight slicing, 9:16 reframing & editable bilingual SRT export |

Also pairs cleanly with **`ffmpeg-skill` & NLEs** — hand `shot-manifest.json`, CMX 3600 `edit.edl`, and `jianying/` drafts straight into FFmpeg (`-16 LUFS`, J/L cut stem mixing), Jianying/CapCut, OpenCut, or DaVinci Resolve.

**Companion Open-Source DevTools (`shot-manifest.json` v1.0 native):**
- **[MuxGate](https://github.com/xixihhhh/muxgate)** ([Website](https://xixihhhh.github.io/muxgate/)) — Single static Go async media gateway with **zero double-billing SHA-256 cache**, **auto-mirror asset vault**, `shot-manifest.json` batch execution & **hard USD budget guard** for Seedance / Kling / Wan / Veo (`brew install xixihhhh/tap/muxgate`).
- **[CutBridge](https://github.com/xixihhhh/cutbridge)** ([Website](https://xixihhhh.github.io/cutbridge/)) — Timeline converter with downgrade markers for **`shot-manifest.json` ↔ DaVinci Resolve (FCPXML v1.10) / Premiere Pro / CapCut & Jianying / OTIO** + visual timeline `git diff` & 8-rule pre-delivery linter ([install CutBridge](https://github.com/xixihhhh/cutbridge#readme)).

<a id="examples"></a>

## 6 Runnable Production Packs

All **6 Production Packs** (plus the [30-Second Quick-Try Pack](examples/quick-try/README.en.md)) carry CI-verified manifests that pass `validate_plan.py` offline right after cloning. Packs 1–2 bundle real local media for `--delivery` and export QA; Packs 3–6 bundle validated multi-block CSV manifests (`block-manifest.csv`, `shot-plan.csv`, `edit-timeline.csv`) without claiming unreviewed generated video as finished film:

| # | Production Pack | Format & Included Artifacts | Verified Offline Command |
|---|---|---|---|
| **1** | **[*The Last Letter*](examples/last-letter/README.en.md)** | 8s 9:16 bundled MP4, storyboard, bilingual SRTs, `scenes.csv`, `--delivery` manifests | `python3 scripts/check_export.py examples/last-letter/media/last-letter.mp4 --layout portrait --require-audio --srt skills/dramake/assets/examples/last-letter/last-letter.en.srt --scene-list skills/dramake/assets/examples/last-letter/scenes.csv --edit-timeline skills/dramake/assets/examples/last-letter/edit-timeline.csv` |
| **2** | **[Reviewed Edit Handoff](examples/edit-handoff/README.en.md)** | 36s bundled local media, 1.25x speed + `dissolve:0.5`, `output_sha256`, 12-frame sheets | `python3 scripts/validate_plan.py --delivery --timeline skills/dramake/assets/examples/edit-handoff/edit-timeline.csv --jobs skills/dramake/assets/examples/edit-handoff/generation-jobs.csv --candidates skills/dramake/assets/examples/edit-handoff/candidate-scorecard.csv` |
| **3** | **[90s Live-Action Family Drama](examples/live-action-90s/README.en.md)** | *The Unclaimed Dinner*: 4 blocks, 14 shots, gapless 90s timeline & `cost-plan.csv` | `python3 scripts/validate_plan.py --block-manifest examples/live-action-90s/block-manifest.csv --shot-plan examples/live-action-90s/shot-plan.csv --timeline examples/live-action-90s/edit-timeline.csv --cost examples/live-action-90s/cost-plan.csv` |
| **4** | **[90s Pet-Led Standalone](examples/standalone-90s/README.en.md)** | *The Cats Steal Back the Sun*: 3 blocks, 12 shots with 6-field physics & gag contracts | `python3 scripts/validate_plan.py --block-manifest examples/standalone-90s/block-manifest.csv --shot-plan examples/standalone-90s/shot-plan.csv --timeline examples/standalone-90s/edit-timeline.csv` |
| **5** | **[Anthology Episode](examples/anthology-episode/README.en.md)** | *Night Shift Lost-and-Found*: 4 blocks, 15 shots, text plate (`TP_TICKET_01`) & voice locks | `python3 scripts/validate_plan.py --block-manifest examples/anthology-episode/block-manifest.csv --shot-plan examples/anthology-episode/shot-plan.csv --timeline examples/anthology-episode/edit-timeline.csv` |
| **6** | **[Serialized Drama](examples/serialized-episode/README.en.md)** | *Ten Minutes Before Closing*: 4 blocks, 14 shots & cross-episode `story-memory.csv` | `python3 scripts/validate_plan.py --block-manifest examples/serialized-episode/block-manifest.csv --shot-plan examples/serialized-episode/shot-plan.csv --timeline examples/serialized-episode/edit-timeline.csv --story-memory examples/serialized-episode/story-memory.csv` |

<a id="docs"></a>

## Documentation, Evaluation & Local Validation

| Entry | Purpose |
|---|---|
| [English Skill](skills/dramake/SKILL.en.md) · [中文主 Skill](skills/dramake/SKILL.md) | Full workflow, 10 iron rules, and trigger spec |
| [Evaluation & Deterministic Verification](docs/evaluation.md) · [中文评测说明](docs/evaluation.zh-CN.md) | 8 offline-blocked short-drama failure modes, 35 structured evals (138 expectations) & zero fabricated scores |
| [`dramake-mcp` Server Guide](mcp/README.md) · [`mcp/server.json`](mcp/server.json) | Zero-dependency Python 3 stdio MCP server & client setup |
| [Directing, camera & pacing](skills/dramake/references/en/directing-camera-and-pacing.md) | Directorial intention, camera contracts, internal cuts & pacing curves |
| [Comedy & animated performance](skills/dramake/references/en/comedy-and-animated-performance.md) | Macro reversal, muted gag legibility, reaction holds & hybrid acting |
| [Identity, voice & prop locks](skills/dramake/references/en/identity-voice-and-reference-locks.md) · [Prop Bible](skills/dramake/assets/templates/en/prop-bible.md) | Character, wardrobe, recurring props, post text plates & reference authority |
| [Spatial blocking](skills/dramake/references/en/spatial-blocking-and-world-state.md) · [Series memory](skills/dramake/references/en/series-memory-and-source-adaptation.md) | Location anchors, reflection/giant scale, long-source slicing & character knowledge |
| [Model routing](skills/dramake/references/en/model-router.md) · [Spend authorization](skills/dramake/references/en/authorization-and-batch.md) | Runtime schema resolver, replaceable model cards, caps & stop boundaries |
| [Physics & failure modes](skills/dramake/references/en/physics-and-failure-modes.md) · [QA & repair](skills/dramake/references/en/qa-and-repair.md) | Contact physics, motion vectors, blind candidate scoring & minimal repair |
| [Job recovery](skills/dramake/references/en/production-operations-and-recovery.md) · [Editing & release](skills/dramake/references/en/editing-delivery-and-release.md) | Idempotency keys, timeout recovery, editable delivery & export preflight |
| [MCP bridges & `shot-manifest.json`](skills/dramake/references/en/mcp-bridges.md) | `dramake-mcp`, `clipforge-mcp`, `hotclip-mcp`, `ffmpeg-skill` configs & v1.0 schema |
| [Tested observations](benchmarks/tested-observations.en.md) · [Validation report](evals/benchmark-report.en.md) | Dated observations, 35 eval cases & evidence boundaries |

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

python3 evals/check_evals.py
python3 -m unittest discover -s tests -v
python3 scripts/check_bilingual.py
python3 scripts/package_skill.py --verify
```

</details>

## Star History

<a href="https://www.star-history.com/#xixihhhh/ai-short-drama-skill&amp;Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=xixihhhh/ai-short-drama-skill&amp;type=Date&amp;theme=dark" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=xixihhhh/ai-short-drama-skill&amp;type=Date" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=xixihhhh/ai-short-drama-skill&amp;type=Date" width="100%" />
 </picture>
</a>

## Install, Contribute, Security & License

- **Live Website**: [xixihhhh.github.io/ai-short-drama-skill](https://xixihhhh.github.io/ai-short-drama-skill/) ([中文站](https://xixihhhh.github.io/ai-short-drama-skill/zh.html) · [`llms.txt`](docs/llms.txt))
- **Packaged Archive**: [`dist/dramake.skill`](dist/dramake.skill?raw=true) · [Releases](https://github.com/xixihhhh/ai-short-drama-skill/releases) · [Agent Install Guide](install.md)
- **Community & Governance**: [Contributing](CONTRIBUTING.en.md) · [Code of Conduct](CODE_OF_CONDUCT.md) · [Security Policy](SECURITY.md) · [Privacy & Data Flow](PRIVACY.md) · [Issues](https://github.com/xixihhhh/ai-short-drama-skill/issues)
- **Metadata**: [Changelog](CHANGELOG.en.md) · [Citation](CITATION.cff) · Licensed under [MIT](LICENSE)

<div align="center">

**Start from text. Accept with evidence. Turn clips into a film.**

</div>
