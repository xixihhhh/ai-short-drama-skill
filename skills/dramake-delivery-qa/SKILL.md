---
name: dramake-delivery-qa
description: Validate reviewed media handoffs, render local rough-cut previews, HTML storyboard boards, CMX 3600 EDL, Jianying drafts, and unified shot-manifest.json packages, run export preflight and scene-cut diff checks, and bridge into ClipForge, HotClip, or FFmpeg.
license: MIT
metadata:
  author: Dramake contributors
  version: 1.0.0
  category: video-production
  tags: ai-video, delivery, roughcut, edl, jianying, ffmpeg, scene-cuts, mcp, shot-manifest
---

# Dramake: Delivery QA, Rough-Cut & NLE Handoff

Turn accepted clips and manifests into verified rough cuts, editable NLE packages, clean technical exports, and structured MCP handoffs. Generated is not edited; uploaded is not released.

## When to Use

- Auditing an `edit-timeline.csv` against approved source ranges, `output_sha256` checksums, track gaps, speed math, and paired dissolves (`--delivery`), while keeping `deliverables/` clean from internal `qa/` tables (`init_project.py --clean-deliverable` / `--clean-script`).
- Rendering an offline rough-cut preview MP4, HTML storyboard review board, CMX 3600 EDL, Jianying draft, or unified `shot-manifest.json` without external paid APIs.
- Verifying final MP4 orientation, audio presence, UTF-8 SRT cue bounds, and PySceneDetect hard-cut parity.
- Handing off finished cuts or manifests to `clipforge-mcp`, `hotclip-mcp`, or `ffmpeg-skill`.

## Workflow

1. **Validate Delivery Handoff & Clean Deliverables** — Follow [editing-delivery-and-release.md](../dramake/references/en/editing-delivery-and-release.md):

```bash
python3 scripts/init_project.py --clean-script qa/script-draft.md deliverables/script.md
python3 scripts/validate_plan.py --delivery \
  --timeline edit-timeline.csv \
  --jobs generation-jobs.csv \
  --candidates candidate-scorecard.csv
```

2. **Generate Paged Reference Sheets & Verified Tail Frames**:

```bash
python3 scripts/reference_frames.py sheets reference.mp4 review.jpg
python3 scripts/reference_frames.py tail reference.mp4 last.png
```

3. **Render Local Rough-Cut & Editable NLE Artifacts** — Use `render_roughcut.py` to build a playable rough-cut preview, interactive HTML storyboard board, CMX 3600 EDL, Jianying draft (`draft_content.json`), and `shot-manifest.json` (`schema_version: "1.0"`):

```bash
python3 scripts/render_roughcut.py --timeline edit-timeline.csv --out-dir dist-review/
```

4. **Run Export Preflight & Scene-Cut Diff** — Check display orientation (accounting for rotation/SAR), required audio, SRT cue validity, and missing/unexpected hard cuts against PySceneDetect:

```bash
python3 scripts/check_export.py final.mp4 \
  --layout portrait \
  --require-audio \
  --srt final.en.srt \
  --scene-list scenes.csv \
  --edit-timeline edit-timeline.csv
```

5. **Bridge to Downstream MCP & Post Tools** — Read [mcp-bridges.md](../dramake/references/en/mcp-bridges.md) to pass `shot-manifest.json` or rendered masters to `clipforge-mcp` (product/commerce polish & re-renders), `hotclip-mcp` (highlight clipping, ASR subtitles, portrait reframing), or `ffmpeg-skill` (custom filters, loudness normalization, dual-aspect mastering).

## Key References

- [editing-delivery-and-release.md](../dramake/references/en/editing-delivery-and-release.md) · [mcp-bridges.md](../dramake/references/en/mcp-bridges.md)
- Runnable examples: `examples/edit-handoff/` and `examples/last-letter/`
