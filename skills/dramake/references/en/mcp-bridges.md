# MCP Bridges & Unified `shot-manifest.json` Handoff

[简体中文](../mcp-bridges.md)

Dramake remains provider-neutral and never binds you to one platform or MCP server. When you want one agent session to connect Dramake's directing, storyboarding, and timeline manifests with downstream synthesis, highlight clipping, or local mastering tools, use standard MCP (Model Context Protocol) bridges and the unified cross-repo `shot-manifest.json` (`schema_version: "1.0"`).

## Ecosystem Integration Flywheel

| Downstream tool | Role in the pipeline | Handoff artifacts |
|---|---|---|
| **`dramake-mcp`** ([xixihhhh/ai-short-drama-skill `mcp/`](https://github.com/xixihhhh/ai-short-drama-skill/tree/main/mcp)) | Zero-dependency Python 3 stdlib local MCP server exposing 9 deterministic offline tools (`init_project`, `validate_plan`, `continuity_patch`, `estimate_cost`, `render_roughcut`, `check_export`, `reference_frames`, `build_animatic_preview`, `optimize_episode_budget`) | 13 production CSVs, offline `animatic.html`, ClipForge/MuxGate/NodeReel budget bundles, `roughcut.mp4`, phone-frame `storyboard.html`, `edit.edl`, `jianying/`, `shot-manifest.json` |
| **`clipforge-mcp`** ([xixihhhh/clipforge](https://github.com/xixihhhh/clipforge)) | Keyless stock/TTS rough synthesis, locked-product commerce narratives, captions, BGM, and rapid preview renders (`clipforge_import_shot_manifest` / `clipforge_export_shot_manifest`) | `shot-manifest.json`, character/product references, beat dialogue |
| **`hotclip-mcp`** ([xixihhhh/hotclip](https://github.com/xixihhhh/hotclip)) | Local ASR transcription (SenseVoice / Paraformer / FireRedASR / Qwen3-ASR), highlight extraction from full episodes, 9:16 reframing, offline phone-frame review, and editable SRT export | Accepted master MP4, `shot-manifest.json`, `edit-timeline.csv`, bilingual SRTs |
| **`ffmpeg-skill`** (local FFmpeg / ffprobe skill or CLI) | Proxy normalization, `-16 LUFS` loudness leveling, lossless remuxing, soft/burned subtitles, custom filter graphs, and dual-aspect mastering | `shot-manifest.json`, `edit-timeline.csv`, separated audio/video stems |

## Zero-Clone Ready-to-Use MCP Client Configuration

Merge the snippet below into your Claude Code (`.mcp.json`), Codex CLI, Cursor, or OpenClaw MCP configuration. `dramake-mcp` runs directly via `python3 mcp/dramake_mcp.py` with zero external packages, while sibling servers launch directly from official GitHub Release tarballs with **zero repo cloning**; enable only services you have authorized, and never commit API keys.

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
      ],
      "env": {
        "CLIPFORGE_BASE_URL": "http://localhost:3000",
        "CLIPFORGE_LLM_BASE_URL": "https://your-openai-compatible-endpoint/v1",
        "CLIPFORGE_LLM_API_KEY": "${CLIPFORGE_LLM_API_KEY}",
        "CLIPFORGE_LLM_MODEL": "your-model-id"
      }
    },
    "hotclip": {
      "command": "npx",
      "args": [
        "-y",
        "https://github.com/xixihhhh/hotclip/releases/download/v0.39.0/hotclip-mcp-0.39.0.tgz"
      ],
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
2. Run `python3 scripts/render_roughcut.py --timeline edit-timeline.csv --out-dir dist-review/` to generate `roughcut.mp4`, the offline phone-frame `storyboard.html` review board, `edit.edl`, `jianying/`, and `shot-manifest.json` in one pass.
3. Hand `shot-manifest.json` to `clipforge-mcp`, `hotclip-mcp`, or `ffmpeg-skill` for variant matrices, mastering filters, `-16 LUFS` loudness normalization, J/L cut stem mixing, or dual-aspect encoding.
4. Run `python3 scripts/check_export.py --layout ... --require-audio --srt ... --scene-list ... --edit-timeline ...` to pass the pre-release technical gate.

## Unified `shot-manifest.json` Schema (`schema_version: "1.0"`)

`shot-manifest.json` is the single machine-readable contract shared across **Dramake ↔ ClipForge ↔ HotClip** (matching `render_roughcut.py:build_shot_manifest()` verbatim). It must never contain API keys, temporary signed URLs, or private absolute paths.

### Top-Level Fields

| Field | Type | Description |
|---|---|---|
| `schema_version` | string | Fixed `"1.0"` for cross-repo compatibility validation |
| `source_tool` | string | Fixed `"dramake"` (cross-repo consumers accept `"dramake"`, `"clipforge"`, `"hotclip"`) |
| `title` | string | Film or episode title |
| `fps` | number | Working and delivery frame rate (`24`, `25`, `29.97`, `30`) |
| `aspect_ratio` | string | Target display ratio (`"9:16"`, `"16:9"`, `"1:1"`, etc.) |
| `duration_s` | number | Total timeline duration in seconds |
| `tracks` | array | Normalized track entries, each strictly containing `id`, `kind` (`"video"` \| `"audio"` \| `"subtitle"` \| `"overlay"`), and `label`; audio/subtitle/overlay tracks attach their `events[]` |
| `shots` | array | **Primary visual shots ONLY** (each with `media_kind: "video" \| "image"`, `source_uri`, source/timeline intervals, transitions, `prompt`, `hook`, `score`, `subtitles`); **never mix audio/dialogue/music/SFX rows into `shots[]`** |
| `audio_events` | array | Top-level summary of dialogue/ambience/music/SFX events (aligned with `kind: "audio"` tracks) |
| `extensions.dramake` | object | Dramake-specific director metadata: `schema_profile`, `resolution`, `blocks[]`, `shot_metadata` (`block_id`, `job_id`, `accepted_range_id`, `qa_status`, etc.), and `deliverables` |

### Example `shot-manifest.json` (Matches `render_roughcut.py` Output 1:1)

```json
{
  "schema_version": "1.0",
  "source_tool": "dramake",
  "title": "The Last Letter",
  "fps": 24.0,
  "aspect_ratio": "9:16",
  "duration_s": 8.0,
  "tracks": [
    {
      "id": "v1",
      "kind": "video",
      "label": "Main Video",
      "name": "Main Video",
      "event_count": 3,
      "duration_s": 8.0
    },
    {
      "id": "audio:dialogue:main",
      "kind": "audio",
      "label": "Audio · dialogue/main",
      "name": "Audio · dialogue/main",
      "track_type": "dialogue",
      "event_count": 1,
      "duration_s": 2.5,
      "events": [
        {
          "id": "A01",
          "track_type": "dialogue",
          "track_id": "main",
          "source_uri": "dialogue_a01.wav",
          "source_in_s": 0.0,
          "source_out_s": 2.5,
          "timeline_in_s": 0.0,
          "timeline_out_s": 2.5,
          "duration_s": 2.5,
          "speed": 1.0,
          "transition_in": "cut",
          "transition_out": "cut",
          "audio_route": "mix",
          "qa_status": "approved",
          "provenance_note": "clean dialogue stem"
        }
      ]
    },
    {
      "id": "subtitle:main",
      "kind": "subtitle",
      "label": "Subtitles",
      "name": "Subtitles",
      "event_count": 3,
      "duration_s": 8.0,
      "events": [
        { "index": 1, "start_s": 0.0, "end_s": 2.5, "text": "The last train left in the rain." }
      ]
    }
  ],
  "shots": [
    {
      "id": "E01",
      "title": "establish missed departure and mysterious letter",
      "media_kind": "video",
      "source_uri": "last-letter.mp4",
      "source_in_s": 0.0,
      "source_out_s": 2.5,
      "timeline_in_s": 0.0,
      "timeline_out_s": 2.5,
      "duration_s": 2.5,
      "speed": 1.0,
      "transition_in": "cut",
      "transition_out": "cut",
      "prompt": "Rainy platform bench with sealed envelope; camera: wide -> slow push-in -> medium",
      "hook": "The last train left in the rain.",
      "score": null,
      "subtitles": [
        { "index": 1, "start_s": 0.0, "end_s": 2.5, "text": "The last train left in the rain." }
      ]
    }
  ],
  "audio_events": [
    {
      "id": "A01",
      "track_type": "dialogue",
      "track_id": "main",
      "source_uri": "dialogue_a01.wav",
      "source_in_s": 0.0,
      "source_out_s": 2.5,
      "timeline_in_s": 0.0,
      "timeline_out_s": 2.5,
      "duration_s": 2.5,
      "speed": 1.0,
      "transition_in": "cut",
      "transition_out": "cut",
      "audio_route": "mix",
      "qa_status": "approved",
      "provenance_note": "clean dialogue stem"
    }
  ],
  "extensions": {
    "dramake": {
      "schema_profile": "director-handoff-v1",
      "resolution": { "width": 540, "height": 960 },
      "blocks": [
        { "block_id": "B01", "job_ids": ["J01"], "shot_ids": ["E01"], "qa_statuses": ["approved"] }
      ],
      "shot_metadata": {
        "E01": {
          "block_id": "B01",
          "job_id": "J01",
          "accepted_range_id": "R01:platform",
          "qa_status": "approved"
        }
      },
      "deliverables": {
        "roughcut_mp4": "roughcut.mp4",
        "storyboard_html": "storyboard.html",
        "edl": "edit.edl",
        "jianying_draft": "jianying/draft_content.json"
      }
    }
  }
}
```

## Security & Authorization Boundaries

- Enforce the upload scope and spend-cap rules in [authorization-and-batch.md](authorization-and-batch.md) before sending local footage or reference photos to any remote MCP tool.
- Use project-relative paths inside `shot-manifest.json` (no `..` traversal); never store private home paths, API keys, or temporary signed URLs.
- After any downstream MCP tool returns a render, re-run `check_export.py` and Dramake's cold-viewer QA gate—tool success never implies release approval.
