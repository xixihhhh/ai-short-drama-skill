# `dramake-mcp` — Zero-Dependency Local MCP Server

`dramake-mcp` completes the **Open AI Video Suite** three-repo MCP triangle alongside [`clipforge-mcp`](https://github.com/xixihhhh/clipforge) and [`hotclip-mcp`](https://github.com/xixihhhh/hotclip).

It is a **pure Python 3 stdlib** MCP stdio JSON-RPC 2.0 server (`mcp/dramake_mcp.py`, `0755`) with **zero third-party pip packages, zero cloud API keys, and zero telemetry**. Every tool directly delegates to Dramake's real offline scripts in `skills/dramake/scripts/` so CLI and MCP behavior stay 100% identical.

## 9 Deterministic Tools

| Tool | Backing Script | What It Does Offline |
|---|---|---|
| `init_project` | `skills/dramake/scripts/init_project.py` | Scaffolds `script` / `pack` / `full` project folders, isolates `deliverables/` from `qa/`, and strips QA tables (`clean_script`) |
| `validate_plan` | `skills/dramake/scripts/validate_plan.py` | Checks 13 CSVs, delivery, model-specific shot constraints and episode continuity. Includes proposed field edits on failure. |
| `continuity_patch` | `skills/dramake/scripts/continuity_bible.py` | Previews edits and rechecks a corrected copy in memory. Leaves the input file untouched. |
| `estimate_cost` | `skills/dramake/scripts/estimate_cost.py` | Computes best, expected, and capped request counts and spend from `cost-plan.csv` before any paid API call |
| `render_roughcut` | `skills/dramake/scripts/render_roughcut.py` | One-shot `out_dir` bundle producing `roughcut.mp4`, zero-CDN phone-frame `storyboard.html`, `edit.edl`, `jianying/`, and `shot-manifest.json` v1.0 |
| `check_export` | `skills/dramake/scripts/check_export.py` | Verifies exported video display orientation (rotation + SAR), required audio, UTF-8 SRT bounds, and PySceneDetect hard-cut parity |
| `reference_frames` | `skills/dramake/scripts/reference_frames.py` | Generates paged 12-frame per-cell timecoded review contact sheets through the final frame (`sheets`) or extracts exact decoded tail frames (`tail`) |
| `build_animatic_preview` | `skills/dramake/scripts/animatic_builder.py` | Builds a zero-CDN single-file offline HTML5 interactive animatic beatboard with SVG framing & camera-move arrows, synced dialogues, Hook-3s score, cliffhanger check, pacing curve heatmap, cast share, and continuity status |
| `optimize_episode_budget` | `skills/dramake/scripts/budget_router.py` | Tier-routes 10–80 shot episodes across 14 active video models (HappyWan / Wan 4.0 up to 45s, Seedance 2.6 / Flash, MAGI-2 Apache-2.0 / MAGI-2.5, Meta Muse Video 2, Veo 3.1, Vidu Q3, Wan 3.0, Kling 4.5, MiniMax H3, Lightricks LTX-2.5 Fast 1440p / LTX-2.5 Pro DFR / LTX-2 open-weights) + local static/stock using user-configurable reference rates (`rates_path`), supports `commercial_safe_only` (`commercial-api` / `open-weights-apache2` only), intercepts retired Sora API IDs, routes >30s–45s dialogue one-takes to HappyWan without splitting, auto-splits over-limit shots to exact sums, and exports ClipForge / MuxGate / NodeReel manifests with official provider Model IDs and `license_tier` metadata |

## Quick MCP Client Setup

Works out of the box with **Claude Code** (`.mcp.json`), **OpenAI Codex**, **Cursor**, and **OpenClaw** over standard MCP stdio (`2024-11-05` / `2025-03-26` newline-delimited JSON-RPC, plus automatic `Content-Length` framing fallback):

```json
{
  "mcpServers": {
    "dramake": {
      "command": "python3",
      "args": ["mcp/dramake_mcp.py"]
    }
  }
}
```

> Run from the repository root (or replace `"mcp/dramake_mcp.py"` with the absolute path to `mcp/dramake_mcp.py`). Media tools (`render_roughcut`, `check_export`, `reference_frames`, and `validate_plan` with `delivery: true`) require local `ffmpeg` and `ffprobe` on `PATH`.

## Playable Animatic Beatboard, 14-Model Lineup, `license_tier` & Tiered Budget Routing (v1.7.1)

Build an offline interactive beatboard with pacing diagnostics directly from `shot-manifest.json`, `dialogues.v1.json`, and an optional `continuity-bible.json`:

```json
{
  "manifest": "output/shot-manifest.json",
  "dialogues": "output/dialogues.v1.json",
  "continuity_bible": "skills/dramake/assets/examples/continuity-bible.json",
  "episode_id": "ep01",
  "output_html": "output/animatic.html",
  "lang": "en"
}
```

Tier-route an episode across video models and export ready-to-import ClipForge / MuxGate / NodeReel manifests. All built-in unit rates are user-configurable reference estimates (never live API quotes); pass `rates_path` to override with your live account pricing:

```json
{
  "input_path": "examples/live-action-90s/shot-plan.csv",
  "strategy": "balanced",
  "commercial_safe_only": true,
  "output_bundle_dir": "output/budget-bundle"
}
```

## Preview and recheck a repair

Send the following arguments to `validate_plan`. The sample has five errors, so the tool sets `isError`. Its JSON response includes `continuity_patch`, the same object as `continuity_report.continuity_patch`.

```json
{"continuity_bible":"skills/dramake/assets/examples/continuity-conflicts.json"}
```

Call `continuity_patch` with the same arguments for a read-only preview. Review the `edits` and give each `instruction` to Claude or Codex for a targeted revision. To test the exact edits, call `continuity_patch` again with those arguments plus `patch` set to the returned object. A successful check returns the full `patched_bible` and `continuity_report.ok=true`. Save it separately if desired. A changed proposal or any `unresolved` conflict blocks application.

Call `validate_plan` with `{"model_shots":"skills/dramake/assets/examples/model-shots.json"}` to compile all fourteen active timed presets (HappyWan / Wan 4.0 45s flagship, Seedance 2.6 / Flash, MAGI-2 Apache-2.0 / MAGI-2.5, Meta Muse Video 2, Veo 3.1, Vidu Q3, Lightricks LTX-2.5 Fast 1440p A2V / LTX-2.5 Pro DFR / LTX-2, Wan 3.0, Kling 4.5, MiniMax H3) with `license_tier` & `provenance_disclosure`, and enforce retired Sora API interception (`sora`/`sora-2`/`sora-2-pro`, shut down 2026-09-24). Review `model_report.issues` and `model_report.warnings` (such as Muse Video 2 `upscale_required` or MiniMax H3 `trim_required`) before using any prompt. The server never fetches reference media or submits jobs.

For an optional integration test, run `uv run --with mcp==2.4.1 tests/mcp_sdk_smoke.py` from the repository root. The same test supports `mcp==1.30.0`. Both clients check all nine tools, the patch round trip, rejection of a modified proposal, all fourteen presets + Sora retirement block, `build_animatic_preview`, and `optimize_episode_budget` (including `commercial_safe_only`).

## Check two episodes and export one

Call `validate_plan` with the following arguments. `continuity_report` and `continuity_markdown` are returned inline, including on a conflict. This tool writes no files.

```json
{"continuity_bible":"skills/dramake/assets/examples/continuity-bible.json"}
```

Pass the same bible to `render_roughcut`. Inspect `artifacts.dialogues` and `artifacts.output_manifest`. Both contain the same logical cues. Use `output_dialogues` to change the sidecar path or export it alone.

```json
{
  "timeline": "examples/quick-try/edit-timeline.csv",
  "continuity_bible": "skills/dramake/assets/examples/continuity-bible.json",
  "episode_id": "ep01",
  "project_id": "last-letter",
  "revision": "r2",
  "output_manifest": "output/shot-manifest.json"
}
```

For SRT input use `srt` and `dialogue_map` instead of the episode arguments. [Identity and timing rules](../skills/dramake/references/en/episode-continuity.md) explain how to keep speakers, IDs and semantic revisions stable.

## Pairing with Sibling Open AI Video Suite MCP Servers

```json
{
  "mcpServers": {
    "dramake": {
      "command": "python3",
      "args": ["mcp/dramake_mcp.py"]
    },
    "clipforge": {
      "command": "npx",
      "args": [
        "-y",
        "--package",
        "https://github.com/xixihhhh/clipforge/releases/download/v0.13.2/clipforge-mcp-0.3.2.tgz",
        "clipforge-mcp"
      ]
    },
    "hotclip": {
      "command": "npx",
      "args": [
        "-y",
        "https://github.com/xixihhhh/hotclip/releases/download/v0.39.0/hotclip-mcp-0.39.0.tgz"
      ]
    }
  }
}
```

## Verify Locally

```bash
python3 mcp/dramake_mcp.py --version
python3 -m unittest tests/test_mcp_server.py -v
```
