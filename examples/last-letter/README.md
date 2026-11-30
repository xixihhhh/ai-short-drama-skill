# 《末班信》

![雨夜站台的信封，星形火漆，清晨的邮筒](../../skills/dramake/assets/examples/last-letter/storyboard.webp)

[下载 8 秒竖屏样片](../../skills/dramake/assets/examples/last-letter/last-letter.mp4?raw=true) · [原始分镜图](../../skills/dramake/assets/examples/last-letter/storyboard.webp?raw=true) · [中文字幕](../../skills/dramake/assets/examples/last-letter/last-letter.zh.srt?raw=true) · [英文字幕](../../skills/dramake/assets/examples/last-letter/last-letter.en.srt?raw=true) · [English](README.en.md)

末班车走了，一枚星形火漆让人认出寄信人。三幅画面由 AI 为本示例生成。车站底噪和两声提示音由 FFmpeg 合成，字幕独立于画面，可以重写。视频为 540 × 960、24 fps，两个硬切分别在 2.500 和 5.000 秒。

### 核对剪辑点

从仓库根目录进入安装包目录，下面的检查只需 Python 和 ffprobe。包里提供了从这支成片检测得到的场景表。

```sh
cd skills/dramake
d=assets/examples/last-letter
python3 scripts/check_export.py "$d/last-letter.mp4" --layout portrait --require-audio \
  --srt "$d/last-letter.zh.srt" --scene-list "$d/scenes.csv" --edit-timeline "$d/edit-timeline.csv"
```

成功时会显示三条字幕和两个匹配的硬切。试着在剪辑表副本里把 E01 的出点和 E02 的入点同时从 2.5 改为 3 秒（两列分别是 `timeline_out_s` 和 `timeline_in_s`）。复查应报告 3.000 秒缺少计划切点，2.500 秒出现额外切点。

换成自己的成片时，用 [PySceneDetect](https://www.scenedetect.com/docs/latest/cli.html) 生成新的场景表。以下命令用 0.7.3 验证过，输出目录取一个新名字。

```sh
scenedetect -i "$d/last-letter.mp4" -o scene-review detect-content list-scenes -f scenes.csv
python3 scripts/check_export.py "$d/last-letter.mp4" --scene-list scene-review/scenes.csv \
  --edit-timeline "$d/edit-timeline.csv"
```

默认允许切点相差 100 毫秒，可用 `--cut-tolerance-ms` 调整。检查按主视频轨配对硬切，允许成对溶解区间内出现画面变化。闪光或低对比切换会影响检测，可按报告时间回看。把 MP4 和任一 SRT 放进 HotClip 或字幕编辑器，即可用同一组时间码继续改词。

在 OpenCut v0.3.0 的 **Captions → Import** 中选择 SRT 即可接着排版。用这两个语言版本经过 HotClip 导出的文件实测，OpenCut 的解析器均读到三条字幕，起点依次为 0、2.5、5 秒。[OpenCut 字幕导入源码](https://github.com/OpenCut-app/OpenCut/blob/v0.3.0/apps/web/src/components/editor/panels/assets/views/captions.tsx)
