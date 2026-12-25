# 30-Second Offline Quick Try (Zero API Keys)

Experience Dramake's local director toolchain in 30 seconds with **zero cloud API keys**, using only Python 3 and FFmpeg.

## 1. Run One Command

From the repository root:

```bash
python3 scripts/render_roughcut.py \
  --timeline examples/quick-try/edit-timeline.csv \
  --out-dir /tmp/dramake-try
```

`render_roughcut.py` automatically picks up sibling `subtitles.srt` and `shot-plan.csv` and writes a complete offline review bundle into `/tmp/dramake-try/`:

- `roughcut.mp4` — playable 9:16 H.264 + AAC rough cut
- `storyboard.html` — zero-CDN phone-frame review board with `<video controls>`, 9:16 Douyin / TikTok / Reels / Shorts safe-zone overlays, synced captions, shot cards, and **Copy Revision Prompt for Agent**
- `edit.edl` — CMX 3600 EDL for DaVinci Resolve / Premiere Pro
- `jianying/` — editable Jianying / CapCut draft (`draft_content.json` + `draft_meta_info.json`)
- `shot-manifest.json` — unified cross-repo `schema_version: "1.0"` handoff for ClipForge & HotClip

## 2. Change One Line & See It Instantly

1. Open `examples/quick-try/subtitles.srt` and change line 3 (or change the cut between `E01` and `E02` in `edit-timeline.csv` from `2.5` to `2.0`).
2. Re-run the exact command above.
3. Open `/tmp/dramake-try/storyboard.html` in any browser:
   - Toggle **Douyin / TikTok / Reels / Shorts** safe zones over the phone player.
   - Click any shot card or timeline clip to seek directly to that cut.
   - Flag a shot as **Revise** / **Retake**, add a director note, and click **Copy Revision Prompt for Agent**.
