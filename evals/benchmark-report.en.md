# Dramake v1.5.0 Validation Report

[简体中文](benchmark-report.md)

Date: 2026-12-30

This release validates structured `evals/evals.json` v2.0 (32 representative scenarios, 127 objective pass/fail expectations, 70 mapped deterministic checks, 39 verified repository file references) and uses GitHub Actions CI (`ci.yml` + `security.yml`) plus local deterministic tests to verify the zero-dependency 9-tool `dramake-mcp` server, all 6 runnable production packs, 5-language READMEs and bilingual parity, all 10 main/modular skills, ecosystem distribution manifests, all 13 production templates, offline animatic beatboard / tiered budget routing / rough-cut / handoff / cut-diff tooling, and packaged archive integrity.

## Covered Scenarios (32 Cases)

1. 90-second live-action family short with user-selected execution surfaces and a spend cap;
2. 3-minute anthology episode with recurring character voices and native dialogue;
3. Parent-block gating after wardrobe drift, flipped phone orientation, and glass penetration;
4. Replaceable execution surfaces without platform lock-in;
5. Repairing a static 10-second single-line talking-head shot;
6. Non-photoreal 2D motion-comic style lock;
7. Blocking parallel paid generation when upload/spend authorization is missing;
8. Product label text mutation and extra fingers;
9. Photoreal cute pet short inside a live-action setting;
10. Beginner starting from a 300-word prose story;
11. Rejecting unmotivated camera-move stacking;
12. Fixing voice drift for one heroine across clips;
13. Separating scene boundaries from seamless tail-frame continuations;
14. Dual 9:16 Douyin and 16:9 YouTube deliverables from shared canon without blind cropping;
15. High-density 90-second Douyin pacing rewrite without regressing into dozens of 5-second clips;
16. Wan 3 mixed-reference multi-speaker native dialogue, music-free stems, R2V/first-last-frame exclusivity, and input-video duration budgeting;
17. Reusable workflow for recurring/text props, reversing/veering/detachment physics vectors, and sensory impact shots;
18. Macro causal spine, planted major reversal, and background reaction characters for a 90-second two-cat buffet comedy;
19. Muted gag-legibility contract (blind spot, audience advantage, reaction hold, macro consequence) for a falling-salmon beat;
20. Animated-actor hybrid performance in a photoreal world with prop physics locks and staff/cat mouth binding;
21. Multi-character lobby chase, giant statue scale, and mirror reflection topology via `spatial-plan.csv` and reverse spatial pass;
22. Serialized 40-chapter mystery novel adaptation using `story-memory.csv`, `valid_from/valid_to`, character knowledge, and `resume_cursor`;
23. Paid job timeout → `unknown` recovery via `idempotency_key`, confirmation invalidation on prompt edits, and candidate lineage;
24. Reviewed local media handoff (`--delivery`), speed-adjusted duration math, paired dissolves, `output_sha256` verification, and paged timecoded sheets;
25. Offline export preflight (`check_export.py`) for display orientation (rotation + SAR), required audio, and UTF-8 SRT cue bounds;
26. PySceneDetect scene-list diff against `edit-timeline.csv` (`--scene-list` + `--edit-timeline`) to flag missing or unexpected hard cuts;
27. Scope-appropriate workspace scaffolding with `init_project.py`;
28. Separating clean client-facing scripts from internal `qa/` checklists and self-check tables via `init_project.py --clean-deliverable` and `--clean-script`;
29. Offline rough-cut MP4, HTML storyboard board, CMX 3600 EDL, Jianying draft, and `shot-manifest.json` generation via `render_roughcut.py`;
30. Composable modular sub-skills (`dramake-wan3`, `dramake-anti-slop-review`, `dramake-delivery-qa`) bridged to `clipforge-mcp`, `hotclip-mcp`, and `ffmpeg-skill` via `mcp-bridges.md`.
31. Cross-episode script and storyboard checks for costume, injuries, prop custody, speaker IDs and timing.
32. Dialogue IDs, source windows and cut-spanning subtitle projections in RevCut and CutBridge handoffs.

## Deterministic Checks

The v1.5.0 tests also exercise playable offline animatic beatboard generation (`animatic_builder.py` + `docs/animatic-lab.html`), multi-model tiered budget routing with user-configurable reference rates, exact-sum over-limit shot splitting, and ClipForge/MuxGate/NodeReel production exports (`budget_router.py`), five timed storyboard presets, protected field edits, stale proposals, and all 64 combinations of the continuity lab’s six switches. `tests/mcp_sdk_smoke.py` verifies all 9 tools against both official Python MCP SDK `1.30.0` and `2.4.1`.

GitHub Actions CI (`.github/workflows/ci.yml`) and the local unit test suite verify:

- Synchronization and version parity across English-first `README.md`, Simplified Chinese `README.zh-CN.md`, compatible `README.en.md`, Japanese/Korean/Spanish READMEs (`README.ja.md`, `README.ko.md`, `README.es.md` with 5-language switcher), and all reference/template/example/report pairs;
- Both `skills/dramake/SKILL.md` and `skills/dramake/SKILL.en.md` stay at or under 500 lines and route every core capability;
- All 9 modular sub-skills (`skills/dramake-*/SKILL.md`) carry valid YAML frontmatter, version `1.5.0`, concise instructions, and pass standalone isolation checks (zero `../` parent-traversal links);
- Multi-client plugin manifests (`plugin.json`, `.claude-plugin/`, `.agents/plugins/`, `.codex-plugin/`, `.cursor-plugin/`, `.clawhub/manifest.json`, `skills.sh.json`) and `mcp/server.json` are valid JSON matching version `1.5.0` and listing all 10 skills;
- End-to-end stdio JSON-RPC 2.0 tests (`tests/test_mcp_server.py`) for the zero-external-dependency Python 3 stdlib `mcp/dramake_mcp.py` 9-tool server (both NDJSON and `Content-Length` framing);
- Structured `evals/evals.json` v2.0 passes `evals/check_evals.py` and `tests/test_evals_schema.py` (32 evals, 127 objective expectations, 70 deterministic checks, 39 verified file references), documented in bilingual `docs/evaluation.md` / `docs/evaluation.zh-CN.md`;
- All 6 runnable production packs (`last-letter`, `lowfps-demo`, `standalone-90s`, `live-action-90s`, `anthology-episode`, `serialized-episode`) plus the 30-second quick-try pack pass `tests/test_examples.py` and `validate_plan.py` offline;
- The 1280×640 director monitor social card (`docs/assets/social-preview.png`) and GitHub Pages `og:image`/`twitter:image` meta tags pass automated asset and budget checks;
- Security CI workflow `.github/workflows/security.yml` runs Python AST unsafe-call / `shell=True` inspection, repository secret pattern scanning, workflow permission/expression hardening checks, and Bandit static analysis;
- End-to-end README CLI tests (`--out-dir` roughcut/phone-frame review/EDL/Jianying/`shot-manifest.json` v1.0 contract verifying audio tracks never leak into `shots[]`) pass;
- All 13 CSV templates validate cleanly through `validate_plan.py`;
- Unaccepted parents, sparse 20–30s blocks, overlong shots, unknown voices, missing physics/impact/comedy/speaker contracts, duplicate active `idempotency_key` rows, failed-MUST-HIT acceptances, and unauthorized spend plans are rejected;
- Media delivery handoff, export preflight, scene-cut diff, project initialization, cost estimation, rough-cut/NLE export, and `--clean-deliverable` tests pass;
- `package_skill.py --verify` confirms the distributable `dist/dramake.skill` archive matches the repository;
- Removed brand copy and private credentials do not appear in public repository files.

## Evidence Boundaries

These checks validate instruction coverage, file synchronization, CLI tooling behavior, and planning constraints—not guaranteed output quality from any video generation model. Model capabilities, limits, and prices must be verified at execution time; candidate acceptance always requires direct media, audio, frame-step, physics, and cold-viewer evidence.
