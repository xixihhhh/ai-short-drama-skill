# MCP 桥接与统一 `shot-manifest.json` 交接协议

[English](en/mcp-bridges.md)

Dramake 保持服务商中立，不强制绑定任何单一平台或 MCP 服务。当用户需要在同一个 Agent 会话里把 Dramake 的导演编排、分镜、时间线与下游生成、切片或后期工具打通时，可通过标准 MCP（Model Context Protocol）桥接与三仓统一的 `shot-manifest.json`（`schema_version: "1.0"`）完成零摩擦交接。

## 典型生态协同闭环

| 下游工具 | 承担环节 | 交接介质 |
|---|---|---|
| **`dramake-mcp`** ([xixihhhh/ai-short-drama-skill `mcp/`](https://github.com/xixihhhh/ai-short-drama-skill/tree/main/mcp)) | 零外部依赖的 Python 3 标准库本地 MCP 服务，提供 9 个确定性离线工具（`init_project`、`validate_plan`、`continuity_patch`、`estimate_cost`、`render_roughcut`、`check_export`、`reference_frames`、`build_animatic_preview`、`optimize_episode_budget`） | 13 份制片 CSV、离线动态故事板 `animatic.html`、分层预算生产包、`roughcut.mp4`、手机框 `storyboard.html`、`edit.edl`、`jianying/`、`shot-manifest.json` |
| **`clipforge-mcp`** ([xixihhhh/clipforge](https://github.com/xixihhhh/clipforge)) | 品牌/带货剧情的零成本素材合成、商品原图锁定、配音、字幕与快速预览出片（`clipforge_import_shot_manifest` / `clipforge_export_shot_manifest`） | `shot-manifest.json`、角色/商品参考图、分镜台词 |
| **`hotclip-mcp`** ([xixihhhh/hotclip](https://github.com/xixihhhh/hotclip)) | 成片或长集本地转写（SenseVoice / Paraformer / FireRedASR / Qwen3-ASR）、高光切片、9:16 竖屏重排、离线审片页与可编辑字幕导出 | 已验收成片 MP4、`shot-manifest.json`、`edit-timeline.csv`、双语 SRT |
| **`ffmpeg-skill`**（本地 FFmpeg / ffprobe 技能或 CLI） | 代理转码、响度标准化（`-16 LUFS`）、无损封装、烧录/外挂字幕、自定义滤镜与横竖屏双母版交付 | `shot-manifest.json`、`edit-timeline.csv`、分轨音视频 |

## 开箱即用的零克隆 MCP 客户端配置

将下面的片段合并进 Claude Code（`.mcp.json`）、Codex CLI、Cursor 或 OpenClaw 的 MCP 配置中。`dramake-mcp` 直接以零第三方依赖的 `python3 mcp/dramake_mcp.py` 启动，同生态服务采用官方 GitHub Release 压缩包**无需克隆仓库即可零配置启动**；只启用你实际授权的服务，密钥永远不要提交到仓库。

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

### 与 `ffmpeg-skill` 协同

若客户端已安装本地 `ffmpeg-skill`（或允许直接调用本机 `ffmpeg` / `ffprobe`），Dramake 的交接顺序如下：

1. 使用 `python3 scripts/validate_plan.py --delivery` 校验所有本地素材、验收区间与 `output_sha256`（并由 `init_project.py --clean-deliverable` / `--clean-script` 保持交付文案与内部 QA 隔离）；
2. 使用 `python3 scripts/render_roughcut.py --timeline edit-timeline.csv --out-dir dist-review/` 一次性输出 `roughcut.mp4`、离线手机框审片页 `storyboard.html`、`edit.edl`、`jianying/` 与 `shot-manifest.json`；
3. 把 `shot-manifest.json` 传给 `clipforge-mcp`、`hotclip-mcp` 或 `ffmpeg-skill` 执行变体生成、母版滤镜、响度均衡（`-16 LUFS`）、J/L cut 混音或双画幅封装；
4. 最后用 `python3 scripts/check_export.py --layout ... --require-audio --srt ... --scene-list ... --edit-timeline ...` 完成发布前技术门禁。

## 统一 `shot-manifest.json` 契约（`schema_version: "1.0"`）

`shot-manifest.json` 是 **Dramake ↔ ClipForge ↔ HotClip** 共享的唯一机器可读交接契约（与 `render_roughcut.py:build_shot_manifest()` 输出 100% 一致），不包含任何密钥、临时签名链接或私有绝对路径。

### 核心顶层字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `schema_version` | string | 固定为 `"1.0"`，用于跨仓兼容性校验 |
| `source_tool` | string | 固定为 `"dramake"`（下游统一识别 `"dramake"` / `"clipforge"` / `"hotclip"`） |
| `title` | string | 作品或单集标题 |
| `fps` | number | 工作与交付帧率（如 `24`、`25`、`29.97`、`30`） |
| `aspect_ratio` | string | 交付画幅，如 `"9:16"`、`"16:9"`、`"1:1"` |
| `duration_s` | number | 成片总时长（秒） |
| `tracks` | array | 标准化轨道数组，每项严格包含 `id`、`kind`（`"video"` \| `"audio"` \| `"subtitle"` \| `"overlay"`）与 `label`；音轨/字幕轨/叠加轨的事件附在各自 `events[]` 中 |
| `shots` | array | **仅包含主视觉镜头**（带 `media_kind: "video" \| "image"`、`source_uri`、源/时间线区间、转场、`prompt`、`hook`、`score`、`subtitles`）；**严禁混入任何对白/音乐/音效轨** |
| `audio_events` | array | 独立的对白/环境声/音乐/音效事件汇总（与 `tracks[]` 中 `kind: "audio"` 轨道事件对齐） |
| `extensions.dramake` | object | Dramake 专属导演元数据：`schema_profile`、`resolution`、`blocks[]`、`shot_metadata`（`block_id`、`job_id`、`accepted_range_id`、`qa_status` 等）及 `deliverables` |

### 示例 `shot-manifest.json`（与 `render_roughcut.py` 实测输出一致）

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

## 安全与授权边界

- 在把任何本地视频或参考图提交给远端 MCP 工具前，遵守 [authorization-and-batch.md](authorization-and-batch.md) 的上传范围与费用上限约定；
- `shot-manifest.json` 只写项目相对路径（禁止 `..` 目录穿越），不得写入绝对私人目录、API Key 或临时签名 URL；
- 下游 MCP 工具返回成片后，仍须回到 Dramake 的 `check_export.py` 与冷观众门禁验收，不能以“工具调用成功”替代成片通过。
