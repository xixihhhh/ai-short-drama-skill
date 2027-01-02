# Dramake Evaluation & Deterministic Verification

[简体中文](evaluation.zh-CN.md)

Dramake does **not** publish synthetic LLM win-rate numbers, self-graded rubrics, or fabricated quality percentages. Video generation quality depends on the user's chosen model, live surface parameters, and direct inspection of rendered pixels and audio.

Instead, Dramake separates what can be **deterministically verified offline (100% reproducible on every commit)** from what must always be judged by a human cold viewer on real media.

## 8 Short-Drama Failure Modes Blocked Deterministically Offline

Every failure class below is caught locally with zero cloud API keys before paid batch execution or final release:

| # | Real Short-Drama Failure Mode | Offline Deterministic Gate | Blocking Script / MCP Tool |
|---|---|---|---|
| **1** | **Broken parent contaminating downstream clips** (wardrobe/prop/physics defect unlocked to children) | Rejects any executable child row in `continuity-ledger.csv` whose `accepted_parent_clip` is not `accepted` or lacks `observed_exit_state` / `tail_frame` | `scripts/validate_plan.py` · `validate_plan` |
| **2** | **Static "talking-head freeze" & over-fragmented 5s clip piles** | Rejects `>=20s` blocks with `<4` edit beats, `>=10s` blocks with `<2` beats, rows with unchanged `value_before == value_after`, or shots exceeding parent block duration | `scripts/validate_plan.py` · `validate_plan` |
| **3** | **Voice drift, uncleared voice refs & wrong-speaker lip sync** | Cross-checks `voice_id` across `voice-bible.csv`, `block-manifest.csv`, and `audio-continuity.csv`; requires explicit cleared `rights_status` and `visible_mouth_owner` + `non_speaker_mouth_state` | `scripts/validate_plan.py` · `validate_plan` |
| **4** | **Unconstrained contact physics & unreadable muted gags** | Requires `physical_event_contract` on contact blocks, all 6 vector/phase fields on contact shots, `impact_pattern` on impact shots, and all 6 gag fields whenever comedy beats are declared | `scripts/validate_plan.py` · `validate_plan` |
| **5** | **Duplicate paid retries & runaway spend caps** | Rejects duplicate active `idempotency_key` jobs (`submitted`/`processing`/`unknown`), requires `changed_variable` on child retries, and enforces `cap_requests >= blocks * candidates` with explicit `authorization_mode` | `scripts/validate_plan.py` · `scripts/estimate_cost.py` |
| **6** | **Silently replaced media files or unreviewed candidate sign-off** | `--delivery` checks `output_sha256` against local files, verifies `accepted_range_id`, 1 ms speed/dissolve duration math, gapless main video coverage, and rejects `accepted` candidates with `must_hit_result == fail` | `scripts/validate_plan.py --delivery` · `validate_plan` |
| **7** | **Rotated 9:16 exports, missing audio, bad SRTs & slipped cuts** | Checks display orientation via rotation + SAR, fails on missing audio or SRT cues exceeding video duration, and diffs PySceneDetect CSV cuts 1-to-1 against `edit-timeline.csv` | `scripts/check_export.py` · `check_export` |
| **8** | **QA checklists leaking into client scripts or audio leaking into `shots[]`** | `--clean-deliverable` + `--clean-script` strip QA tables/tags into clean `deliverables/`; `shot-manifest.json` v1.0 strictly isolates audio tracks in `audio_events[]` | `scripts/init_project.py` · `scripts/render_roughcut.py` |

## Structured Eval Suite Coverage (`evals/evals.json` v2.0)

`evals/evals.json` defines **36** scenario evals spanning **8** production categories, containing **141** concrete pass/fail `expectations` (3–5 per scenario), **82** mapped `deterministic_checks`, and **51** verified repository file references—all continuously validated by `evals/check_evals.py` in GitHub Actions CI.

| Category | Evals | What the Objective Expectations Check |
|---|---:|---|
| `story-and-pacing` | 2 | Beginner prose intake, 3s/10s high-density Douyin hook & beat contracts without 5s fragmentation |
| `character-prop-voice-canon` | 4 | Voice Bible locking, non-photoreal 2D style locks, photoreal pet behavior locks, recurring prop/text-plate canon |
| `directing-and-spatial` | 4 | Anti-static beat replacement, rejecting decorative camera stacking, dual 9:16/16:9 composition, `spatial-plan.csv` anchor/mirror/scale topology |
| `model-routing-and-budget` | 8 | Provider-neutral routing, Wan 3 R2V exclusivity & 30s budget, 14-model storyboard bounds (HappyWan 45s/70-ref flagship, MAGI-2 Apache-2.0/2.5, Muse Video 2 720p, Veo 3.1 4/6/8s, Vidu Q3, LTX-2.5 Fast 1440p A2V / Pro DFR / LTX-2) + `license_tier` + Sora retirement guard, and `--commercial-safe-only` tiered budget routing with official provider Model IDs |
| `physics-and-anti-slop-qa` | 5 | Parent gating on glass penetration/wardrobe drift, extra-finger/label-text separation, cross-scene re-anchor, reverse/impact vectors, clean deliverables |
| `comedy-and-performance` | 3 | Macro causal spine, 6-field muted gag legibility (`0.6–1.0s` hold), animated-actor hybrid performance & closed-mouth non-speaker locks |
| `series-memory-and-recovery` | 3 | `continuity-bible.json`, Cross-episode `story-memory.csv` character-knowledge gating (`valid_from/valid_to`), timeout `unknown` job recovery via `idempotency_key` |
| `delivery-and-mcp-handoff` | 7 | `dialogues.v1.json`, `--delivery` SHA-256 & dissolve verification, export orientation/SRT preflight, PySceneDetect cut diff, `init_project.py`, offline rough-cut/Jianying/`shot-manifest.json`, modular sub-skills + MCP bridges |

Breakdown of the **82** mapped deterministic checks (`python3 evals/check_evals.py --json`):
- `validator_gate`: **21** CSV/cross-file/model/delivery gates
- `unit_test`: **22** automated `unittest` suites
- `script`: **10** local Python/FFmpeg CLI tools
- `mcp_tool`: **5** end-to-end `dramake-mcp` stdio JSON-RPC tool bindings
- `reference`: **24** bilingual directing/routing specification documents

## Reproducible Verification Commands

Clone the repository and run every verification check locally with zero cloud API keys:

```bash
# 1. Validate structured evals schema, 141 expectations & all 51 file references
python3 evals/check_evals.py --json

# 2. Run the full automated unit & end-to-end test suite (MCP server, 6 example packs, plugins, CLI, handoff)
python3 -m unittest discover -s tests -v

# 3. Validate all 13 empty production CSV templates together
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

# 4. Verify multilingual documentation parity & deterministic packaged archive (< 300 KB)
python3 scripts/check_bilingual.py
python3 scripts/package_skill.py --verify
```

## Evidence Boundaries (What Scripts Cannot Replace)

Offline deterministic gates prove plan integrity, spend boundaries, file hashes, technical orientation/SRT compliance, hard-cut alignment, and MCP/NLE schema contracts. They **cannot** guarantee aesthetic acting quality, emotional resonance, lip-sync naturalness, or zero visual artifacts from external generative video models.

Final release always requires inspecting:
1. Paged 12-frame timecoded contact sheets (`scripts/reference_frames.py sheets`);
2. Slow-motion playback of contact physics and motion direction;
3. Muted playback for visual storytelling & comedy legibility;
4. Real-time audio playback & A-B voice consistency checks;
5. A cold-viewer comprehension check.
