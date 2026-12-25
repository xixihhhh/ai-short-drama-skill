---
name: dramake-delivery-qa
description: Validate reviewed media handoffs, render local rough-cut previews, HTML storyboard boards, CMX 3600 EDL, Jianying drafts, and unified shot-manifest.json packages, run export preflight and scene-cut diff checks, and bridge into ClipForge, HotClip, or FFmpeg.
license: MIT
metadata:
  author: Dramake contributors
  version: 1.1.0
  category: video-production
  tags: ai-video, delivery, roughcut, edl, jianying, ffmpeg, scene-cuts, mcp, shot-manifest
---

# Dramake: Delivery QA, Rough-Cut & NLE Handoff

Turn accepted clips and manifests into verified rough cuts, offline phone-frame review boards, editable NLE packages, clean technical exports, and structured cross-repo `shot-manifest.json` handoffs. Generated is not edited; uploaded is not released. Fully self-contained for standalone use.

## Mandatory Delivery Rules

1. **Accepted-Range Integrity**: Every event in `edit-timeline.csv` must map to a completed job (`output_sha256` match) and an `accepted` candidate review's explicit `accepted_ranges` (`(source_out_s - source_in_s) / speed == timeline_out_s - timeline_in_s`).
2. **Gapless Primary Video & Paired Dissolves**: Primary `video/main` track cannot contain silent gaps; any overlap requires matching `dissolve:<sec>` on both outgoing and incoming events.
3. **Editable Subtitles & Safe Zones**: Keep captions in UTF-8 `.srt` files timed inside `0..video_duration_ms`; inspect 9:16 Douyin/TikTok/Reels/Shorts safe zones before burning text.
4. **Unified Cross-Repo `shot-manifest.json` v1.0**:
   - `schema_version: "1.0"`, `source_tool: "dramake"`, `fps`, `aspect_ratio`, `tracks[]`, `shots[]`, `audio_events[]`, `extensions.dramake`.
   - Every track uses `{ id, kind: "video" | "audio" | "subtitle" | "overlay", label }`.
   - `shots[]` contains **primary visual shots ONLY** (`media_kind: "video" | "image"`); audio stems live in `tracks[]` (`kind: "audio"`) and `audio_events[]`—never mixed into `shots[]`.
   - Use portable project-relative paths (no `..` traversal, no API keys, no signed URLs).

## Core `edit-timeline.csv` Schema

```csv
event_id,track_type,block_id,job_id,source_uri,source_in_s,source_out_s,timeline_in_s,timeline_out_s,speed,frame_transform,transition_in,transition_out,audio_route,caption_id,title_layer_id,grade_id,accepted_range_id,provenance_note,qa_status,track_id
```

## Five-Step Offline Delivery Workflow (Requires Python 3 + FFmpeg)

1. **Clean Scripts & Verify Delivery Handoff**:

```bash
python3 scripts/init_project.py --clean-script qa/script-draft.md deliverables/script.md
python3 scripts/validate_plan.py --delivery \
  --timeline edit-timeline.csv \
  --jobs generation-jobs.csv \
  --candidates candidate-scorecard.csv
```

2. **Generate Paged Contact Sheets & Verified Tail Frames**:

```bash
python3 scripts/reference_frames.py sheets reference.mp4 review.jpg
python3 scripts/reference_frames.py tail reference.mp4 last.png
```

3. **Render Full Offline Review Bundle in One Pass** (`roughcut.mp4`, phone-frame `storyboard.html` with 9:16 safe zones & Agent revision prompt copy, `edit.edl`, `jianying/`, `shot-manifest.json`):

```bash
python3 scripts/render_roughcut.py --timeline edit-timeline.csv --out-dir dist-review/
```

4. **Run Export Preflight & PySceneDetect Hard-Cut Diff**:

```bash
python3 scripts/check_export.py final.mp4 \
  --layout portrait \
  --require-audio \
  --srt final.en.srt \
  --scene-list scenes.csv \
  --edit-timeline edit-timeline.csv
```

5. **Zero-Clone MCP Handoff** (pass `shot-manifest.json` or master MP4 to sibling tools):
   - **ClipForge MCP (`v0.13.1`)**: `npx -y --package https://github.com/xixihhhh/clipforge/releases/download/v0.13.1/clipforge-mcp-0.3.1.tgz clipforge-mcp`
   - **HotClip MCP (`v0.38.1`)**: `npx -y https://github.com/xixihhhh/hotclip/releases/download/v0.38.1/hotclip-mcp-0.38.1.tgz`
   - **Local `ffmpeg-skill`**: `-16 LUFS` loudness normalization, J/L cut stem mixing, dual-aspect encoding.

## Full Suite & Reference Library

- Install the full Dramake pack (offline Python scripts + runnable `examples/quick-try/` & `examples/last-letter/` + 24 guides):
  `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en`
- Reference docs on GitHub:
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/editing-delivery-and-release.md
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/mcp-bridges.md
