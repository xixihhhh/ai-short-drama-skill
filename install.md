# Installing Dramake (Guide for AI Agents & Creators)

> **For AI Agents**: Read this file end-to-end before installing or troubleshooting Dramake. Dramake is provider-neutral and requires **zero cloud API keys** for planning, validation, offline rough-cut rendering, phone-frame review, EDL/Jianying export, and technical QA.

## 1. Choose Your Installation Method

### A. Universal Skills CLI (`skills.sh` — Codex, Claude Code, Cursor, OpenClaw, Antigravity)

```bash
# English full entrypoint (standalone)
npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en

# Full bilingual director skill (includes 24 reference docs, 18 templates, and offline Python scripts)
npx skills add xixihhhh/ai-short-drama-skill --skill dramake

# Or install any standalone focused sub-skill on demand:
# dramake-novel-adapt | dramake-character-bible | dramake-storyboard
# dramake-wan3 | dramake-seedance25 | dramake-minimax-h3 | dramake-magi2 | dramake-muse2
# dramake-anti-slop-review | dramake-delivery-qa
npx skills add xixihhhh/ai-short-drama-skill --skill dramake-storyboard
```

### B. Claude Code Native Plugin Marketplace

Uses `.claude-plugin/marketplace.json` and `.claude-plugin/plugin.json`:

```text
/plugin marketplace add xixihhhh/ai-short-drama-skill
/plugin install dramake@dramake
```

### C. OpenAI Codex Native Plugin

Uses `.agents/plugins/marketplace.json`, `.codex-plugin/plugin.json`, and `skills/dramake/agents/openai.yaml`:

```bash
codex plugin add xixihhhh/ai-short-drama-skill
```

### D. Cursor Native Plugin

Uses `.cursor-plugin/marketplace.json` and `.cursor-plugin/plugin.json`:

```text
/add-plugin xixihhhh/ai-short-drama-skill
```

### E. OpenClaw / ClawHub

Uses `.clawhub/manifest.json` (`id: "xixihhhh/dramake"`):

```bash
npx skills add xixihhhh/ai-short-drama-skill --skill dramake
```

### F. WorkBuddy / Offline Archive

Download [`dist/dramake.skill`](dist/dramake.skill?raw=true) (deterministic `< 300 KB` archive containing the complete `skills/dramake/` pack) and import it directly, or clone this repository locally:

```bash
git clone https://github.com/xixihhhh/ai-short-drama-skill.git
cd ai-short-drama-skill
```

---

## 2. Verify Local Prerequisites (Optional, Needed for Offline Scripts Only)

Pure planning/directing needs **zero dependencies**. To run Dramake's offline QA, rough-cut, phone-frame review, and Jianying/EDL scripts locally, verify:

```bash
python3 --version   # Python 3.10+ (stdlib only, no pip packages required)
ffmpeg -version     # FFmpeg + ffprobe (for MP4 rough-cut, contact sheets, export preflight)
ffprobe -version
```

Install FFmpeg if missing:
- **macOS**: `brew install ffmpeg`
- **Ubuntu / Debian**: `sudo apt-get update && sudo apt-get install -y ffmpeg`
- **Windows**: `winget install Gyan.FFmpeg`

---

## 3. 30-Second Verification Test (Zero Paid APIs)

Run the bundled offline quick-try pack to confirm every script works end-to-end:

```bash
python3 scripts/render_roughcut.py \
  --timeline examples/quick-try/edit-timeline.csv \
  --out-dir /tmp/dramake-try
```

Expected output inside `/tmp/dramake-try/`:
- `roughcut.mp4` (8.0s 9:16 H.264 + AAC)
- `storyboard.html` (offline phone-frame review page with 9:16 safe-zone overlays + Copy Revision Prompt for Agent)
- `edit.edl` (CMX 3600)
- `jianying/draft_content.json` & `jianying/draft_meta_info.json`
- `shot-manifest.json` (`schema_version: "1.0"`, cross-repo unified contract)

Validate the bundled film export preflight:

```bash
python3 scripts/check_export.py examples/last-letter/media/last-letter.mp4 \
  --layout portrait --require-audio \
  --srt skills/dramake/assets/examples/last-letter/last-letter.en.srt \
  --scene-list skills/dramake/assets/examples/last-letter/scenes.csv \
  --edit-timeline skills/dramake/assets/examples/last-letter/edit-timeline.csv
```

---

## 4. Connect `dramake-mcp` & Sibling MCP Servers (Open AI Video Suite)

Dramake ships its own **zero-external-dependency Python 3 stdlib MCP server** (`mcp/dramake_mcp.py`, 9 deterministic offline tools: `init_project`, `validate_plan`, `continuity_patch`, `estimate_cost`, `render_roughcut`, `check_export`, `reference_frames`, `build_animatic_preview`, `optimize_episode_budget` — see [`mcp/README.md`](mcp/README.md) & [`mcp/server.json`](mcp/server.json)). Pair it with sibling **ClipForge** and **HotClip** zero-clone MCP servers in your `.mcp.json`, Codex, Cursor, or OpenClaw config:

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

Verify `dramake-mcp` locally:

```bash
python3 mcp/dramake_mcp.py --version
python3 -m unittest tests/test_mcp_server.py -v
```

---

## 5. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `Roughcut error: missing source media` | Relative `source_uri` in `edit-timeline.csv` lives in another folder | Pass `--media-root <dir>` pointing to the media folder (e.g. `examples/last-letter/media`) |
| `ffmpeg failed` or `ffprobe` not found | FFmpeg not installed or not on `PATH` | Install FFmpeg (`brew install ffmpeg` / `apt install ffmpeg` / `winget install Gyan.FFmpeg`) |
| Installed only one sub-skill (`dramake-wan3`) and need `scripts/*.py` | Modular sub-skills are self-contained guidance without bundled scripts | Install the full pack (`npx skills add xixihhhh/ai-short-drama-skill --skill dramake`) or clone the repo |
| `Export check failed: missing cut` | Cut points in `edit-timeline.csv` drift > 100 ms from rendered hard cuts | Inspect timestamps in `storyboard.html` or widen `--cut-tolerance-ms` only after visual verification |
| Need to report an Agent spec or schema bug | See [`.github/AGENT_ISSUE.md`](.github/AGENT_ISSUE.md) | File a structured issue using the **Agent / Skill Spec Issue** template |
