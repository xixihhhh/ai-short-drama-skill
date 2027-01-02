# Changelog

[简体中文](CHANGELOG.md)

## 1.7.2 - 2027-01-02

- **Real Above-the-Fold Interactive Workbench & Animatic Preview Visuals**: Captured a crisp `1440×900` hero screenshot of Dramake's live interactive Animatic Beatboard & 14-Model Router Workbench (`docs/assets/hero-studio.png`) plus a genuine looping 6-shot 16:9 animatic preview GIF (`docs/assets/animatic-preview.gif`) captured directly from running `scripts/animatic_builder.py` with live SVG camera-move vectors, synced `dialogues.v1.json` captions, and verified continuity, embedded prominently above the fold in `README.md`, `README.en.md`, and `README.zh-CN.md`.
- **Version Parity, Manifests & Verification**: Synced version `1.7.2` across all 12 skills, `mcp/dramake_mcp.py` (all 9 tools with complete 4-boolean `annotations`), multi-client plugin manifests (preserving `.claude-plugin/icon.png`), all 5-language READMEs, and bilingual Pages; verified full Python test suite, `scripts/check_bilingual.py`, `claude plugin validate --strict --profile directory .`, 9-viewport headless Chrome check (0 errors, 0px overflow), and rebuilt `< 300 KB` `dist/dramake.skill`.

## 1.7.1 - 2027-01-02

- **Official Directory Readiness: 100% MCP `annotations` & 512×512 PNG Brand Icon**: Completed standard MCP `annotations` (`title`, `readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`) across all 9 `dramake-mcp` tools with automated assertions in `tests/test_mcp_server.py` and `tests/mcp_sdk_smoke.py`; added a crisp 512×512 minimalist geometric PNG icon at `.claude-plugin/icon.png` declared across `plugin.json`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, `.cursor-plugin/plugin.json`, and marketplace manifests so `claude plugin validate --strict .` passes with 0 warnings and 0 `ICON_MISSING`.
- **Zero-Upload Playgrounds & Unified Video Suite Navigation**: Added a concise cross-suite showcase right below the hero in `README.md` / `README.zh-CN.md` linking CutStudio, BeatDeck, CutBridge Inspector, MCPTape SkillGate, ClipForge Visual Gallery, and HotClip Review Challenge; rebuilt `dist/dramake.skill` (< 300 KB) and verified both official Python MCP SDK `1.30.0` & `2.4.1`.

## 1.7.0 - 2027-01-02

- **Added Lightricks `LTX-2.5` (`ltx-2.5-fast` / `ltx-2.5-pro`) expanding the catalog to 14 active presets (`as_of: "2027-01-02"`)**: Added **`ltx-2.5-fast`** (2–20s, up to **1440p**, native multi-shot cuts `[0-5s] ...` + synchronized audio + Audio-to-Video `a2v`, `license_tier: "open-weights-community"`) and **`ltx-2.5-pro`** (2–10s, 720p/1080p, **DFR fine-face & short-text fidelity**, `license_tier: "open-weights-community"`) to `storyboard-profiles.json` and `model_shots.py` with `1440p` resolution validation and HTTPS `source_audio` enforcement.
- **Full `license_tier` metadata & `--commercial-safe-only` commercial routing (`budget_router.py` + `dramake-mcp`)**: Populated `license_tier` (`commercial-api` / `open-weights-apache2` / `open-weights-community`) and `provenance_disclosure` across all 14 active presets; added `--commercial-safe-only` (CLI) / `commercial_safe_only` (MCP) to route strictly to `commercial-api` or `open-weights-apache2` models (including fallback filtering) for zero-ambiguity commercial ad and overseas drama delivery, while keeping all built-in rates labeled as user-configurable reference estimates (`--rates`). Propagated `license_tier` and `provenance_disclosure` across exported **ClipForge / MuxGate / NodeReel** bundles.
- **Evals, interactive lab, manifests & archive sync**: Expanded structured evals to **36**, updated `docs/animatic-lab.html`, bilingual Pages site, bilingual `model-storyboards.md` / `model-router.md`, all 6 `README*.md`, all multi-client plugin manifests, and rebuilt `dist/dramake.skill` (< 300 KB), verified on MCP SDK `1.30.0` & `2.4.1` and real Chrome.

## 1.6.1 - 2026-12-31

- **Added Alibaba flagship HappyWan (Tongyi Wanxiang × HappyHorse, Wan 4.0) to expand the catalog to 12 active presets**: Added **`happywan`** (plus `happywan-prime` accelerated alias) to `storyboard-profiles.json` and `model_shots.py` with `duration_s: [2, 45]` (single-pass **45s** continuous one-takes, 50% longer than Wan 3.0), `480p / 720p / 1080p` @ 24fps, 7 aspect ratios (`16:9`/`9:16`/`1:1`/`21:9`/`4:3`/`3:4`/`adaptive`), native 30+ languages & dialects dialogue + BGM + SFX, `reference_max: {"image": 50, "video": 10, "audio": 10}` (70 total refs), `t2v`/`first_frame`/`first_last_frame`/`r2v`/`video_edit`/`video_extend`, and a 25,000-character prompt limit.
- **Uninterrupted >30s–45s long-take budget routing & multi-provider ID alignment (`budget_router.py`)**: Integrated `happywan` and optional `happywan-prime` with user-configurable reference rates (overridable via `--rates`). Under `quality` and `balanced` strategies, 31–45s continuous dialogue/narrative one-takes route directly to `happywan` without splitting (splitting cleanly only beyond 45s). Production bundles emit aligned provider IDs: ClipForge / DashScope / MuxGate -> `happywan`, OpenRouter / NodeReel -> `alibaba/happywan`, and `provider_routes.fal` -> `alibaba/happy-wan/text-to-video`.
- **Docs, interactive lab, evals & package sync**: Expanded `skills/dramake-wan3/SKILL.md` with a full HappyWan (Wan 4.0) vs. Wan 3.0 matrix, updated bilingual `model-router.md` / `model-storyboards.md`, all 6 `README*.md`, `docs/animatic-lab.html` (45s shot duration support + HappyWan option), bilingual Pages site, 35 structured evals, all multi-client plugin manifests, and rebuilt `dist/dramake.skill` (< 300 KB), verified against MCP SDK `1.30.0` & `2.4.1` and real Chrome 1440/390.

## 1.6.0 - 2026-12-31

- **Late-2026 11-model storyboard catalog & retired Sora guard (`storyboard-profiles.json` + `model_shots.py`)**: Updated catalog `as_of` to `2026-12-31` with `lifecycle: "active"` and official Model IDs on every preset. Added 6 new frontline models alongside Seedance 2.6 / Flash, Wan 3.0, Kling 4.5, and MiniMax H3: **MAGI-2** (Sand.ai 482B MoE: 4–30s, 1080p 25fps, 44.1kHz stereo, 20 combined refs, `[0-4s] ... [4-10s] ...` time-interval cuts), **MAGI-2.5** (hosted flagship: 1080p 25fps single-pass audiovisual, 50 img / 10 vid / 10 aud = 70 refs, `video_edit` & `video_extend`, time-interval cuts), **Meta Muse Video 2** (4–30s, native 720p 24fps with `upscale_required` post-upscale reminder for 1080p/4K, 6 aspect ratios, quoted+timecode dialogue directing & voice timbre, up to 20 images, `continue-video`), **Veo 3.1** (strict discrete 4/6/8s validation & discrete split planning), **Vidu Q3** (1–16s, multi-image character lock, zh/en/ja trilingual audio), and **LTX-2** (local/low-cost open-weights 4K 50fps single-pass DiT, ComfyUI-friendly). Added `deprecated_models` interception blocking `sora` / `sora-2` / `sora-2-pro` (OpenAI Sora API shut down 2026-09-24) with active replacement guidance.
- **Tiered budget router upgrade & official Model ID exports (`budget_router.py`)**: Integrated all 6 new models with explicitly labeled user-configurable reference rates (overridable via `--rates`) and Sora retirement guards. Upgraded `quality` (Seedance 2.6 / MAGI-2 / MAGI-2.5 / Kling 4.5 / Veo 3.1), `balanced` (Muse Video 2 `$0.08/s` reference tier for dialogue acting, Seedance 2.6 / MAGI-2 for complex scenes, Seedance 2.6 Flash / Wan 3.0 for transitions), and `economy` (Muse Video 2 + local open-weights LTX-2 + static plates). Aligned **ClipForge / MuxGate / NodeReel** exported production bundles to official Model IDs (`doubao-seedance-2-6-261215`, `meta/muse-video-2`, `sand-ai/magi-2/text-to-video`, `sand-ai/magi-2.5/text-to-video`, `wan3.0-video`, `fal-ai/ltx-2/text-to-video/fast`, etc.).
- **New standalone sub-skills, interactive lab & manifests**: Added standalone modular sub-skills `dramake-magi2` (covering MAGI-2 & MAGI-2.5 differences) and `dramake-muse2` (expanding the pack to 12 skills), updated all multi-client plugin manifests, bilingual references, 34 structured evals, and `docs/animatic-lab.html` (live per-shot target model routing & official Model ID manifest export), rebuilt `dist/dramake.skill` (< 300 KB), and verified all 9 MCP tools against official Python MCP SDK `1.30.0` and `2.4.1`.

## 1.5.0 - 2026-12-30

- Added playable offline animatic beatboard generator `animatic_builder.py`, MCP tool `build_animatic_preview`, and bilingual [Interactive Animatic Lab](https://xixihhhh.github.io/ai-short-drama-skill/animatic-lab.html): deterministically renders zero-CDN single-file HTML5 beatboards with SVG framing boxes, camera-move arrows (`push`/`pull`/`pan`/`dolly`/`track`/`whip`/`static`), shot-size & focal-length badges, cast tags, synchronized dialogue subtitles, and a top episode pacing diagnostics panel (Hook-3s score, cliffhanger check, interactive pacing curve heatmap, cast share, and continuity status).
- Added multi-model tiered budget router & over-limit shot splitter `budget_router.py` and MCP tool `optimize_episode_budget`: routes 10–80 shot episodes across Seedance 2.6, Seedance 2.6 Flash, Wan 3.0, Kling 4.5, MiniMax H3, and local static/stock under `--strategy quality|balanced|economy` using explicitly labeled user-configurable reference rates (overridable via `--rates <custom-rates.json>`), auto-splits over-limit shots into exact-sum sub-shots, compares tiered vs. single-flagship spend, and exports ready-to-import ClipForge, MuxGate, and NodeReel production manifests.
- Upgraded `dramake-mcp` to 9 zero-dependency offline tools, verified end-to-end against both official Python MCP SDK `1.30.0` and `2.4.1`.

## 1.4.0 - 2026-12-30

- Compile timed storyboard prompts for Seedance 2.6 and Flash, Wan 3.0, Kling 4.5 and MiniMax H3. Check duration, frame controls, audio and reference combinations offline.
- Review `continuity_patch` field edits in CLI and MCP reports. Apply a reviewed proposal to a separate copy and recheck it. The new MCP tool works entirely in memory.
- Try six mistakes in the [two-episode lab](https://xixihhhh.github.io/ai-short-drama-skill/continuity-lab.html), copy repair instructions and download a CLI-compatible patch.

## 1.3.0 - 2026-12-27

- Check a timed series script and storyboard together. JSON and Markdown reports identify unexplained changes in costumes, injuries, prop state or ownership, speaker assignments and timing.
- Export a complete `dialogues.v1.json` alongside the shot manifest. Cross-cut projections keep their dialogue IDs and speed-adjusted source intervals. Script IDs and SRT mappings carry across languages.
- Run the two-episode example through the offline CLI or MCP. The structured evaluation set now covers 32 scenarios and 127 expectations.

## 1.2.0 - 2026-12-26

- **Zero-external-dependency 6-tool `dramake-mcp` & stdio E2E tests**: Added the pure Python 3 stdlib stdio JSON-RPC 2.0 MCP server `mcp/dramake_mcp.py` (supporting both NDJSON and `Content-Length` framing), `mcp/server.json`, and `mcp/README.md`, exposing all 6 deterministic offline tools (`init_project`, `validate_plan`, `estimate_cost`, `render_roughcut`, `check_export`, `reference_frames`). Registered `dramake-mcp` in `plugin.json`, `.claude-plugin/plugin.json`, and `.clawhub/manifest.json`, backed by `tests/test_mcp_server.py`, completing the Open AI Video Suite three-repo MCP triangle.
- **Structured `evals/` v2.0 & bilingual honest evaluation docs**: Upgraded `evals/evals.json` to schema v2.0 with 30 scenarios across 8 production categories, 119 objective pass/fail expectations, 66 mapped deterministic checks, and 36 verified repository file references; added `evals/check_evals.py`, `tests/test_evals_schema.py`, and bilingual `docs/evaluation.md` / `docs/evaluation.zh-CN.md` separating 8 offline deterministic gates from human cold-viewer media judgment.
- **6 runnable production packs with real CSV manifests**: Added plot-matched production CSVs (`block-manifest.csv`, `shot-plan.csv`, `edit-timeline.csv`, plus `cost-plan.csv` / `story-memory.csv` where applicable) to `standalone-90s`, `live-action-90s`, `anthology-episode`, and `serialized-episode`, uniting with `last-letter` and `lowfps-demo` into 6 CI-verified offline production packs tested by `tests/test_examples.py`.
- **1280×640 director monitor social preview, 5-language READMEs & `security.yml` CI**: Shipped `docs/assets/social-preview.png` wired into `og:image`/`twitter:image` on the bilingual GitHub Pages site; added Japanese (`README.ja.md`), Korean (`README.ko.md`), and Spanish (`README.es.md`) READMEs with a 5-language switcher verified by `check_bilingual.py`; added `.github/workflows/security.yml` covering Python AST unsafe-call/`shell=True` checks, secret pattern scanning, workflow hardening, and Bandit analysis.
- **Synchronized sibling Open AI Video Suite zero-clone MCP tarballs**: Updated all 5-language READMEs, `install.md`, `mcp/README.md`, `mcp-bridges.md`, `dramake-delivery-qa`, and the GitHub Pages site to `clipforge-mcp v0.3.2` (`v0.13.2/clipforge-mcp-0.3.2.tgz`) and `hotclip-mcp v0.39.0` (`v0.39.0/hotclip-mcp-0.39.0.tgz`).

## 1.1.0 - 2026-12-25

- **One-shot offline rough-cut & phone-frame review bundle**: Upgraded `render_roughcut.py` with `--timeline` and `--out-dir` to output `roughcut.mp4`, a zero-CDN 9:16 phone-frame `storyboard.html` review board (with Douyin/TikTok/Reels/Shorts safe-zone toggles, live synced subtitles, and one-click "Copy Revision Prompt for Agent"), CMX 3600 `edit.edl`, `jianying/` draft, and unified `shot-manifest.json` (`schema_version: "1.0"`) in one pass.
- **Cross-repo `shot-manifest.json` v1.0 hardening & MCP bridge sync**: Enforced visual-only `shots[]` (with `media_kind`), standardized `tracks[]` (`{id, kind, label}`), separate `audio_events[]`, and `extensions.dramake`; synchronized zero-clone Open AI Video Suite MCP release tarballs to `clipforge-mcp v0.3.1` (`v0.13.1/clipforge-mcp-0.3.1.tgz`) and `hotclip-mcp v0.38.1` (`v0.38.1/hotclip-mcp-0.38.1.tgz`).
- **Standalone modular sub-skills & CLI wrappers**: Made all 9 modular sub-skills (`skills/dramake-*/SKILL.md`) 100% self-contained with zero `../` parent-traversal links, added executable top-level wrappers `scripts/check_export.py` and `scripts/reference_frames.py` (`0755`), and added `tests/test_subskills_standalone.py` and `tests/test_readme_cli.py`.
- **Multi-client Agent plugin manifests & install guide**: Added native manifests for universal (`plugin.json`, `skills.sh.json`), Claude Code (`.claude-plugin/plugin.json`), OpenAI Codex (`.agents/plugins/marketplace.json`, `.codex-plugin/plugin.json`, `skills/dramake/agents/openai.yaml`), and Cursor (`.cursor-plugin/plugin.json`, `.cursor-plugin/marketplace.json`), plus brand icons (`docs/brand/icon.svg`, `icon-512.png`), `install.md`, and `tests/test_plugins.py`.
- **30-second quick-try pack, bilingual GitHub Pages site & community health**: Added the zero-API `examples/quick-try/` bundle, upgraded bilingual READMEs with new covers and animated preview, shipped the bilingual GitHub Pages showcase (`docs/index.html`, `docs/zh.html`, `docs/llms.txt`, `docs/sitemap.xml`), added `SECURITY.md`, `PRIVACY.md`, `CODE_OF_CONDUCT.md`, YAML Issue Forms, and Dependabot, and updated CI to `actions/checkout@v7` and `actions/setup-python@v7`.

## 1.0.0 - 2026-12-07

- Switched the root `README.md` to English-first alongside a complete `README.zh-CN.md` (with `README.en.md` kept synced for backwards-compatible links), and added GitHub Actions CI covering unit tests, bilingual parity, all 13 template validators, and skill package verification.
- Added 9 composable, English-first modular sub-skills (`dramake-en`, `dramake-novel-adapt`, `dramake-character-bible`, `dramake-storyboard`, `dramake-seedance25`, `dramake-wan3`, `dramake-minimax-h3`, `dramake-anti-slop-review`, `dramake-delivery-qa`) alongside the full `dramake` skill, plus `.claude-plugin/marketplace.json` and `.clawhub/manifest.json` distribution manifests.
- Added the v1.0.0 local production and delivery toolchain: `init_project.py` workspace scaffolding (with `--clean-deliverable` separating `deliverables/` from `qa/` and `--clean-script` stripping internal QA/self-check tables), `render_roughcut.py` offline rough-cut preview / HTML storyboard / CMX 3600 EDL / Jianying draft / `shot-manifest.json` exporter, `estimate_cost.py` budgeting CLI, and `package_skill.py --verify`.
- Added `mcp-bridges.md` / `en/mcp-bridges.md` documenting ready-to-use `clipforge-mcp`, `hotclip-mcp`, and `ffmpeg-skill` bridges plus the unified `shot-manifest.json` (`schema_version: "1.0"`) contract, and two non-secret example model cards (`model-card.seedance25.example.yaml`, `model-card.wan3.example.yaml`).
- Expanded `evals/evals.json` from 20 to 30 cases, added `evals/benchmark-report.en.md`, and refreshed `benchmarks/tested-observations` with December 2026 notes on Kling 3 Omni, LTX-2.5 self-hosted status, KittenTTS 2 Mini, and Seedance 2.5 / Wan 3.0 Prime.

## 0.9.0 - 2026-11-30

Export checks can compare a PySceneDetect scene list against the main video edit and report missing or unexpected hard cuts. The Last Letter includes an eight-second portrait film, storyboard, English and Chinese SRT files, and an editable handoff.

## 0.8.0 - 2026-11-20

Delivery validation links real media to accepted source ranges and checks speed, track gaps and paired transitions. Reference sheets span the whole clip with per-cell timecodes, and tail extraction uses the final decoded frame. The skill includes the validator and a 36-second low-frame-rate example.

## 0.7.0 - 2026-11-20

- Added an offline export check to the installable skill for display orientation, audio tracks, and sidecar SRT timing.
- Included a tested local French/German voice-over route, an LTX-2.5 dialogue trial, and corrected package links in both READMEs.

## 0.6.0 - 2026-08-30

- Added location anchors, character blocking, reflection topology, giant-scale anchors, impossible-space rules, and a reverse spatial pass to reduce teleportation, wrong exits, duplication, and scale drift.
- Added long-source and series facts, character knowledge, timeline, reveal state, source slicing, and resume cursors for serialized continuity and large-text adaptation.
- Added request fingerprints, idempotency keys, job state, cancellation/recovery, concurrency leases, and candidate lineage; unknown jobs must be recovered before any resubmission.
- Added MUST-HIT-first blind candidate review, single-variable retries, and a separate reviewer role so attractive but unusable takes do not win by default.
- Added a formal edit timeline, usable ranges, media normalization, stems, editable delivery, and pre-release technical gates.
- Added five production templates, five validator families, and regression coverage while keeping named case studies and peer products out of Skill instructions.

## 0.5.1 - 2026-08-28

- Added a reference-asset dependency graph and practical character, location, prop, and storyboard-image methods.
- Scoped multi-pose sheets to identity, empty locations to space, and storyboard images to one frame state to prevent role conflicts and cast duplication.
- Added the acceptance order from composition master to temporal video prompt plus a reference-compilation check.
- Removed named case-study and open-source-project attribution while retaining executable general production rules.

## 0.5.0 - 2026-08-28

- Added previsualization, coverage auditions, and frozen-keyframe gates so video generation does not make the first identity, spatial, and hero-composition decisions.
- Added a mode-aware director prompt compiler, MUST-HIT priorities, event-load downgrade rules, and request fingerprints.
- Reworked routing around exact runtime model IDs and schemas, with current official sources for Wan 3, Seedance 2.5, MiniMax H3, Kling 3 Omni, and static-image routes.
- Made deliverables scope-adaptive instead of creating a full empty production package for local requests.
- Added generation DAG rules, confirmation invalidation/job recovery, and film-level score-arc continuity fields.

## 0.4.0 - 2026-08-26

- Added comedy-legibility and animated-performance guidance: 60–120 second work now establishes a macro causal spine and planted major reversal before local gags, and each gag must change macro state.
- Required every featured gag to record normal state, visible cause, audience advantage, character misread, reaction hold, reveal, and consequence; invalid eyeline or occlusion fails acceptance.
- Added a photoreal-world/real-fur plus animated-actor performance mode with pose/expression masters, anticipation, overshoot, settle, and controlled deformation while still rejecting penetration, teleportation, count drift, and content mutation.
- Added background reaction characters, event-load budgets, and per-line speaker/mouth binding; a cat mouthing a staff line is now P0.
- Expanded character, prop, block, shot, audio, and QA templates, with validator checks for comedy contracts and active-speaker fields.

## 0.3.3 - 2026-08-26

- Added a recurring/cross-scene/text prop bible: lock multi-view geometry, scale, material, and state with a validated high-fidelity image route, then carry `prop_id/state_id/text_plate_id` through storyboard, generation, and acceptance.
- Separated exact text from prop geometry and defaulted to one tracked transparent PNG/vector plate in post, preventing stamps, scales, and packages from changing shape or copy across scenes.
- Compiled reversing, steering, detachment, and collision into start state, control input, world/screen vectors, phase sequence, and stable outcome; reject any pixel motion that contradicts the plan.
- Added an impact-shot structure and Hero Insert route for motivated near-lens occlusion, scale growth, camera response, synchronized sound, and visible consequence at hooks/collisions/climaxes.
- Expanded continuity, block, shot, and QA templates; the validator rejects contact plans without a physical-event contract or impact shots without an impact pattern.

## 0.3.2 - 2026-08-25

- Added an optional high-density 60–120s Douyin pacing preset: conflict by 3 seconds, an immediate objective by 10 seconds, and 18–24 effective beats per 90 seconds.
- Added 15–25-second micro-task loops plus multiple dialogue turns and 4–7 visible actions/reactions per roughly 30-second voiced scene.
- Required one macro goal across the film and a causal bridge for every scene change, while stating that effective beats do not equal cuts or generation requests.
- Added a Wan 3 reference-driven multi-character native-dialogue route with one-to-one image/video/voice binding, full-block performance, clean native audio, R2V/frame-lock exclusivity, and input-video duration budgeting.
- Integrated the preset into both Skill languages, story/directing references, and production briefs, with a new evaluation scenario and automated regression test.

## 0.3.1 - 2026-08-25

- Redesigned the GitHub README hero, quick start, workflow, model routing, validation, and documentation navigation.
- Added a direct comparison with common alternatives and eight built-in capability modules such as Story Doctor, Visual Director, and Continuity Keeper.
- Added Codex, Claude Code, WorkBuddy, and Agent Skills compatibility keywords with explicit validation and installation boundaries.
- Kept the Chinese default and English mirror synchronized.

## 0.3.0 - 2026-08-25

- Adopted the Dramake name and one-Skill positioning: a beginner can start from text and connect a director-level short-drama pipeline.
- Made Chinese the default and added synchronized English mirrors for the README, Skill, references, templates, examples, observations, contributing guide, and issue templates.
- Added directorial intention, value turn, camera contract, motivated movement, internal-shot budget, pacing curve, and scene-boundary rules.
- Added identity, wardrobe, material, voice, and reference-authority locks to stop tail-frame drift, cross-bound voices, and unlimited output-sourced chains.
- Strengthened native dialogue, reference audio, external dubbing, hybrid post, J/L cuts, ambience, and human blind A/B voice QA.
- Added separate landscape/portrait composition, motion, safe-area, and acceptance planning instead of blind cropping.
- Added shot, voice, and audio-continuity templates plus cross-file validation for unaccepted parents, sparse long blocks, shots beyond duration, unknown voices, and invalid spend plans.
- Expanded to 14 scenario evaluations and stated that instruction coverage is not generated-video quality.

## 0.2.0 - 2026-08-25

- Generalized the skill from pet-focused video to live-action, pet, fantasy, animation, branded, UGC, anthology, and serialized productions.
- Added dual-timescale generation blocks and edit beats.
- Separated model, provider, quality tier, and spend authorization.
- Added approved-batch and autopilot-with-cap execution modes plus cost per accepted second.
- Added editable model cards, project canon state, provider-adapter boundaries, content profiles, audio boundary state, and five-way repair dispositions.
- Kept all operating instructions independently written and execution-surface neutral.

## 0.1.0 - 2026-08-25

- Initial provider-neutral Dramake skill.
- Added standalone, anthology, and serialized formats.
- Added capability routing for Wan 3, Seedance 2.5/2.0/Fast, and MiniMax H3 families.
- Added six paid quality modes and dynamic cost planning.
- Added native dialogue, reference audio, external dubbing, hybrid mix, continuity, physics, and cold-viewer QA.
- Added anonymized local observations, templates, validation, contact-sheet, and tail-frame tools.
