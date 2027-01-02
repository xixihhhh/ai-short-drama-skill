# 十四套模型分镜、商用许可分级与时间节拍（含 LTX-2.5 Fast/Pro、HappyWan 45s 与已退役模型拦截）

[English](en/model-storyboards.md) · [可编辑样例](../assets/examples/model-shots.json) · [提示词模板和参数范围](../assets/templates/storyboard-profiles.json)

在安装后的 `dramake/` 目录运行。使用源码时先进入 `skills/dramake/`。

```bash
python3 scripts/validate_plan.py --model-shots assets/examples/model-shots.json --report-json -
```

复制一个镜头到自己的 `dramake.model-shots.v1` 文件，修改主体、开镜状态、运镜、动作节拍与收镜状态。每个有效镜头会输出一条带官方 Model ID、参考分工、台词和音效的提示词。报错的镜头不生成提示词。退出码 1 表示需要先处理 `issues`。MCP 的 `validate_plan` 用 `model_shots` 接收同一文件，结果在 `model_report`。

## 按镜头目标选模板

下表是 Dramake 在 2027 年 1 月 2 日采用的 **14 套活跃分镜预设**（所有条目均标注 `lifecycle: "active"`、`license_tier` 商用许可等级与 `provenance_disclosure` 合规披露提示），只覆盖部分生成模式。提交前请核实实际接口、模型 ID、商用授权和费用。校验过程全程离线，无法判断真实画面和声音质量。

| 预设 | 官方参考 ID | 许可等级 (`license_tier`) | 成片时长 | 提示词与控制点 |
| --- | --- | --- | --- | --- |
| **HappyWan（Wan 4.0）**（阿里通义万相 × HappyHorse） | `happywan`（OpenRouter / NodeReel: `alibaba/happywan`，fal: `alibaba/happy-wan/text-to-video`，另可选 `happywan-prime`） | `commercial-api` | **2–45 秒** | 单次最高 **45 秒**连续长镜（比 Wan 3.0 长 50%，极适合短剧长对白一镜到底）；`480p/720p/1080p` 24fps；原生 30+ 语种与方言对白 + BGM + 音效；最多 **70 参考**（50 图 / 10 影 / 10 音）；支持 `video_edit` / `video_extend`；Prompt 上限 25,000 字符。 |
| [Seedance 2.6](https://docs.volcengine.com/docs/ark/create-video-generation-task-api?lang=zh) | `doubao-seedance-2-6-261215` | `commercial-api` | 4–30 秒 | 分别指定形象、动作和声音参考，台词绑定可见说话人。最多 30 张图、10 段视频和 10 段音频。 |
| [Seedance 2.6 Flash](https://docs.volcengine.com/docs/ark/video-generation-tutorial?lang=zh) | `doubao-seedance-2-6-flash-261215` | `commercial-api` | 4–30 秒 | 用一次运镜预演动作和同步音效。最多 10 张图、5 段视频和 5 段音频。 |
| **MAGI-2**（Sand.ai 482B MoE） | `sand-ai/magi-2/text-to-video` | `open-weights-apache2` | 4–30 秒 | Apache-2.0 开源权重；原生 1080p 25fps、44.1kHz 立体声原生音画；最多 20 条图/影/音综合参考；支持时间区间多镜切换（如 `[0-4s] ... [4-10s] ...`）。 |
| **MAGI-2.5**（Sand.ai 托管旗舰） | `sand-ai/magi-2.5/text-to-video` | `commercial-api` | 4–30 秒 | 原生 1080p 25fps 单 pass 音画（对白/Foley/环境音/配乐）；最多 50 图 + 10 视频 + 10 音频（共 70 参考）；支持 `video_edit` / `video_extend` 与时间区间切镜。 |
| **Meta Muse Video 2** | `meta/muse-video-2` | `commercial-api` | 4–30 秒 | **原生仅 720p 24fps**（填 `1080p`/`4K` 触发 `upscale_required` 外部超分提醒）；6 种画幅（含 `4:3`/`3:4`/`21:9`）；引号+时间码台词导演与音色参考；最多 20 张参考图；支持 `continue-video` 续拍。 |
| **Veo 3.1**（Google） | `google/veo-3.1` | `commercial-api` | **4 / 6 / 8 秒（离散）** | 严格校验离散时长（5s/7s 报 `duration_discrete`，超 8s 拆分为 4/6/8s 组合）；高电影质感、原生音画、支持首尾帧控制。 |
| **Vidu Q3**（生数科技） | `vidu/vidu-q3` | `commercial-api` | 1–16 秒 | 强多图角色锁（最多 7 张图），支持中/英/日（`zh`/`en`/`ja`）三语原生音画。 |
| **LTX-2.5 Fast**（Lightricks 开源社区权重） | `fal-ai/ltx-2.5/text-to-video/fast`（MuxGate: `ltx-2.5-fast`，本地 ComfyUI: `comfyui/ltx-2.5`） | `open-weights-community` | **2–20 秒** | 最高 **1440p**、原生多镜头切镜（`[0-5s] ...`）+ 音画同步 + **Audio-to-Video (`a2v`)** 驱动；商业广告/出海交付需核对社区许可营收阈值或启用 `--commercial-safe-only`。 |
| **LTX-2.5 Pro**（Lightricks 开源社区权重） | `fal-ai/ltx-2.5/text-to-video/pro`（MuxGate: `ltx-2.5-pro`，本地 ComfyUI: `comfyui/ltx-2.5`） | `open-weights-community` | **2–10 秒** | **720p / 1080p**（超 1080p 报 `upscale_required`）、**DFR 精细人脸与短文字保真** + 音画同步 + `a2v`；同样适用社区开源许可分级。 |
| **LTX-2**（Lightricks 开源 DiT） | `fal-ai/ltx-2/text-to-video/fast` | `open-weights-community` | 2–20 秒 | 本地/低成本开源音画一体 DiT，支持单 pass 4K 50fps 与 ComfyUI 工作流。 |
| [Wan 3.0](https://help.aliyun.com/zh/model-studio/wan3-video-generation-api-reference) | `wan3.0-video` | `commercial-api` | 5–30 秒 | 收镜时核对服装和道具归属。首尾帧控制与混合参考分开使用。输入视频加输出不得超过 30 秒。 |
| [Kling 4.5](https://apimart.ai/zh/model/kling-v4-5-preview) | `kling-v4-5` | `commercial-api` | 10–45 秒 | 双关键帧模式填入首帧和尾帧，沿同一轴线写清从开场姿势到收尾姿势的连续动作。画幅按首帧构图。 |
| [MiniMax H3](https://platform.minimax.io/docs/api-reference/video-generation-v2-create) | `minimax/video-h3` | `commercial-api` | 2–15 秒 | 选择 16:9 或 9:16，原生人声或接触音效与动作同步。标准 H3 从 4 秒起生成。2–3 秒的插镜请按 `trim_required` 提示裁掉尾部停留。 |

`duration_s` 填计划剪入成片的整数秒，`generate_s` 包括额外预留的尾部。31–45 秒长对白一镜到底可直接路由至 **HappyWan（Wan 4.0）** 免拆镜；超过 45 秒的 HappyWan 镜头（如 46 秒）会触发 `split_shot` 拆分为 23 秒 + 23 秒。Veo 3.1 仅允许 4、6、8 秒离散槽位，输入 5s/7s 报 `duration_discrete`，输入超过 8s 会按 4/6/8s 离散拆镜（奇数时长提示后期裁切 1 秒）。把前一镜的收尾状态传给后一镜，各自从零秒重新排动作，再次校验。

## 已退役模型拦截（`deprecated_models`）

- OpenAI Sora API（`sora`、`sora-2`、`sora-2-pro`）已于 **2026-09-24 停服**。
- 分镜校验（`model_shots.py`）与分层预算路由（`budget_router.py`）均会直接拦截上述模型，返回 `deprecated_model` 明确错误并推荐活跃替代路线：`seedance-2.6`、`muse-video-2`、`magi-2`、`magi-2.5`、`veo-3.1`（及 45s 长镜旗舰 `happywan`）。

## 绑定素材与声画

- 无参考素材使用 `t2v`，只用首图选择 `first_frame`，双关键帧选择 `first_last_frame` 并同时填写 `first_frame` 与 `last_frame`。Seedance 两种帧模式的画幅均填 `adaptive`。帧模式不能混填 `references`。
- 续拍与编辑模式（Muse Video 2 的 `continue-video`、HappyWan 与 MAGI-2.5 的 `video_edit` / `video_extend`）必须提供 HTTPS `source_video` 占位链接，且不与首尾帧混用，可按需附带符合上限的 `references`。
- 混合参考使用 `r2v`：`references` 每项填写 `type`、`url` 与一个 `role`。HappyWan 与 MAGI-2.5 均支持最多 50 图 + 10 视频 + 10 音频（共 70 条）；Seedance 2.6 支持 30 图/10 视频/10 音频；MAGI-2 限制图/影/音**总计不超过 20 条**；Muse Video 2 支持最多 20 张参考图与 5 段音色参考；Vidu Q3 支持最多 7 张角色参考图；Wan 3.0 限制输入视频总时长 + 输出时长 ≤ 30 秒。
- 共享计划中的素材地址用 HTTPS 占位链接，去除账号、密码、查询参数和片段。不要放入签名链接或私人路径。
- 音频驱动（LTX-2.5 Fast / Pro 的 `a2v` Audio-to-Video 模式）必须提供 HTTPS `source_audio` 且开启 `native_audio: true`，不与 `references` 或 `source_video` 混用。
- 商业广告与出海短剧预算路由可在 `budget_router.py` 传入 `--commercial-safe-only`，强制仅路由 `commercial-api` 与 `open-weights-apache2` 模型并在 ClipForge / MuxGate / NodeReel 生产包中透传 `license_tier` 与 `provenance_disclosure`。
- 每镜使用唯一 `shot_id`。`beats` 从 `at_s: 0` 开始，严格递增且小于 `duration_s`；MAGI-2 / MAGI-2.5 与 LTX-2.5 Fast / Pro 支持为每个节拍附加非重叠 `end_s` 生成 `[0-4s] ... [4-10s] ...` 时间区间切镜；HappyWan 与 MAGI-2.5、Muse Video 2 在开启 `native_audio` 时支持可选 `music` 提示；Muse Video 2 以引号+时间码格式编排对白。关闭 `native_audio` 后请移除声音参考、台词、音效与配乐。
