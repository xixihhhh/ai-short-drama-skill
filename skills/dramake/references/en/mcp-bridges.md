# MCP Bridges & Unified `shot-manifest.json` Handoff

[简体中文](../mcp-bridges.md)

Dramake remains provider-neutral and never binds you to one platform or MCP server. When you want one agent session to connect Dramake's directing, storyboarding, and timeline manifests with downstream synthesis, highlight clipping, or local mastering tools, use standard MCP (Model Context Protocol) bridges and the unified `shot-manifest.json` handoff contract.

## Ecosystem Integration Flywheel

| Downstream tool | Role in the pipeline | Handoff artifacts |
|---|---|---|
| **`clipforge-mcp`** ([xixihhhh/clipforge](https://github.com/xixihhhh/clipforge)) | Keyless stock/TTS rough synthesis, locked-product commerce narratives, captions, BGM, and rapid preview renders | `shot-manifest.json`, character/product references, beat dialogue |
| **`hotclip-mcp`** ([xixihhhh/hotclip](https://github.com/xixihhhh/hotclip)) | Local ASR transcription (SenseVoice / Paraformer / FireRedASR / Qwen3-ASR), highlight extraction from full episodes, 9:16 reframing, and editable SRT export | Accepted master MP4, `edit-timeline.csv`, bilingual SRTs |
| **`ffmpeg-skill`** (local FFmpeg / ffprobe skill or CLI) | Proxy normalization, `-16 LUFS` loudness leveling, lossless remuxing, soft/burned subtitles, custom filter graphs, and dual-aspect mastering | `shot-manifest.json`, `edit-timeline.csv`, separated audio/video stems |

## Ready-to-Use MCP Client Configuration

Merge the snippet below into your Claude Code (`.mcp.json`), Codex CLI, Cursor, or OpenClaw MCP configuration. Enable only servers you have installed and authorized locally, and never commit API keys into a repository.

```json
{
  "mcpServers": {
    "clipforge": {
      "command": "node",
      "args": ["/path/to/clipforge/mcp/clipforge-mcp.mjs"],
      "env": {
        "CLIPFORGE_BASE_URL": "http://localhost:3000",
        "CLIPFORGE_LLM_BASE_URL": "https://your-openai-compatible-endpoint/v1",
        "CLIPFORGE_LLM_API_KEY": "${CLIPFORGE_LLM_API_KEY}",
        "CLIPFORGE_LLM_MODEL": "your-model-id"
      }
    },
    "hotclip": {
      "command": "npx",
      "args": ["tsx", "/path/to/hotclip/src/mcp/server.ts"],
      "env": {
        "HOTCLIP_LLM_BASE_URL": "http://127.0.0.1:11434/v1",
        "HOTCLIP_LLM_MODEL": "your-local-or-remote-model"
      }
    }
  }
}
```

### Pairing with `ffmpeg-skill`

When your agent client has `ffmpeg-skill` (or direct local `ffmpeg`/`ffprobe` access), execute delivery in this order:

1. Run `python3 scripts/validate_plan.py --delivery` to verify local media, accepted ranges, and `output_sha256` digests (keeping client-facing scripts separate from internal `qa/` tables via `init_project.py --clean-deliverable` / `--clean-script`).
2. Run `python3 scripts/render_roughcut.py` to generate a playable rough-cut preview, interactive HTML storyboard, CMX 3600 EDL, Jianying draft (`draft_content.json`), and `shot-manifest.json`.
3. Hand `shot-manifest.json` to `ffmpeg-skill` for custom mastering filters, `-16 LUFS` loudness normalization, J/L cut stem mixing, or portrait/landscape dual-master encoding.
4. Run `python3 scripts/check_export.py --layout ... --require-audio --srt ... --scene-list ... --edit-timeline ...` to pass the pre-release technical gate.

## Unified `shot-manifest.json` Schema (`schema_version: "1.0"`)

`shot-manifest.json` is Dramake's single machine-readable exchange file for MCP servers, local renderers, and NLE importers (Jianying, OpenCut, DaVinci Resolve, Premiere Pro). It must never contain API keys, temporary signed URLs, or private local credentials.

### Top-Level Fields

| Field | Type | Description |
|---|---|---|
| `schema_version` | string | Fixed `"1.0"` for downstream compatibility validation |
| `project_id` | string | Stable project or episode identifier |
| `title` | string | Film or episode title |
| `aspect_ratio` | string | Target display ratio (`"9:16"`, `"16:9"`, `"1:1"`, etc.) |
| `fps` | number | Working and delivery frame rate (`24`, `25`, `30`) |
| `resolution` | object | `{ "width": 1080, "height": 1920 }` |
| `characters` | array | Canonical cast summaries (`character_id`, `voice_id`, `master_ref`) |
| `props` | array | Recurring props and post text plates (`prop_id`, `state_id`, `text_plate_id`) |
| `blocks` | array | 8–30s generation containers, selected model route, QA state, and accepted tail frame |
| `shots` | array | Internal beats/shots with timing, `directorial_intention`, camera path, and physics contract |
| `timeline` | array | Verified source-to-timeline events with track IDs, speed, transitions, and `output_sha256` |
| `deliverables` | object | Output artifact paths (rough-cut MP4, HTML storyboard, EDL, Jianying draft, SRT files) |

### Example `shot-manifest.json`

```json
{
  "schema_version": "1.0",
  "project_id": "last-letter-ep01",
  "title": "The Last Letter",
  "aspect_ratio": "9:16",
  "fps": 24,
  "resolution": { "width": 1080, "height": 1920 },
  "characters": [
    {
      "character_id": "SENDER",
      "voice_id": "V1",
      "master_ref": "masters/sender_canonical.png"
    }
  ],
  "props": [
    {
      "prop_id": "PROP_LETTER_01",
      "state_id": "sealed_star_wax",
      "text_plate_id": "TXT_ENVELOPE_01"
    }
  ],
  "blocks": [
    {
      "block_id": "B01",
      "scene_id": "S1",
      "duration_s": 8.0,
      "selected_route": "wan3-or-seedance25",
      "candidate_status": "accepted",
      "accepted_media": "media/B01_v2.mp4",
      "tail_frame": "media/B01_v2_tail.png"
    }
  ],
  "shots": [
    {
      "shot_id": "SH01",
      "block_id": "B01",
      "start_s": 0.0,
      "end_s": 2.5,
      "directorial_intention": "establish missed departure and mysterious letter",
      "camera_path": "slow push-in",
      "dialogue_or_sound": "distant train departs over rain"
    }
  ],
  "timeline": [
    {
      "event_id": "E01",
      "track_type": "video",
      "track_id": "main",
      "block_id": "B01",
      "job_id": "J01",
      "accepted_range_id": "R01:opening",
      "source_media": "media/B01_v2.mp4",
      "source_in_s": 0.0,
      "source_out_s": 2.5,
      "timeline_in_s": 0.0,
      "timeline_out_s": 2.5,
      "speed": 1.0,
      "transition_out": "cut",
      "output_sha256": "<sha256-recorded-at-review>"
    }
  ],
  "deliverables": {
    "roughcut_mp4": "dist-review/roughcut.mp4",
    "storyboard_html": "dist-review/storyboard.html",
    "edl": "dist-review/edit.edl",
    "jianying_draft": "dist-review/jianying/draft_content.json",
    "subtitles": ["subtitles/en.srt", "subtitles/zh.srt"]
  }
}
```

## Security & Authorization Boundaries

- Enforce the upload scope and spend-cap rules in [authorization-and-batch.md](authorization-and-batch.md) before sending local footage or reference photos to any remote MCP tool.
- Use project-relative paths inside `shot-manifest.json`; never store private home paths, API keys, or temporary signed URLs.
- After any downstream MCP tool returns a render, re-run `check_export.py` and Dramake's cold-viewer QA gate—tool success never implies release approval.
