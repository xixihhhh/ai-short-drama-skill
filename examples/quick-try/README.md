# 30 秒零付费 API 离线体验包

只需本机 Python 3 与 FFmpeg，**无需任何云端 API Key**，30 秒直接体验 Dramake 离线粗剪、手机框审片页、剪映草稿与跨仓 `shot-manifest.json` 交付闭环。

## 1. 一条命令生成完整审片包

在仓库根目录执行：

```bash
python3 scripts/render_roughcut.py \
  --timeline examples/quick-try/edit-timeline.csv \
  --out-dir /tmp/dramake-try
```

脚本会自动读取同目录的 `subtitles.srt` 与 `shot-plan.csv`，一次性在 `/tmp/dramake-try/` 产出：

- `roughcut.mp4` — 可直接播放的 9:16 竖屏粗剪成片
- `storyboard.html` — 零 CDN 离线手机框审片页（内嵌 `<video controls>`、抖音/TikTok/Reels/Shorts 9:16 安全区切换、同步字幕、逐镜卡片与「一键复制修改指令给 Agent」）
- `edit.edl` — CMX 3600 剪辑表（DaVinci Resolve / Premiere Pro）
- `jianying/` — 可编辑剪映草稿（`draft_content.json` + `draft_meta_info.json`）
- `shot-manifest.json` — 对齐 ClipForge 与 HotClip 的三仓统一 `schema_version: "1.0"` 交接文件

## 2. 改一行台词或切点，立刻看到变化

1. 打开 `examples/quick-try/subtitles.srt` 修改第 3 句台词（或在 `edit-timeline.csv` 中把 `E01` 与 `E02` 的切点从 `2.5` 改为 `2.0`）。
2. 重新执行上面同一条命令。
3. 在浏览器打开 `/tmp/dramake-try/storyboard.html`：
   - 切换 **Douyin 抖音 / TikTok / Reels / Shorts** 9:16 安全区遮罩检查字幕位置；
   - 点击任意镜头卡片或时间线片段直接跳转到对应切点；
   - 标记某个镜头为 **Revise / Retake** 并写修改意见，点击「一键复制修改指令给 Agent」直接粘贴给智能体执行定点修复。
