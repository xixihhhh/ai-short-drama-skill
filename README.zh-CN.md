<div align="center">

# Dramake

### 把一段文字，拍成一部能看懂、能衔接、能发布的 AI 短剧

一个面向普通创作者与制作团队、服务商中立的导演级 Agent Skill 套件。从点子、小说、剧本或已有素材起步，在清晰的故事、身份、物理、声音、预算和交付门禁下完成 AI 短剧生产线。

**[English](README.md) | [简体中文](README.zh-CN.md)** · [快速开始](#quick-start) · [模块化 Skill](#modular-skills) · [v1.0 工具链](#v1-toolchain) · [模型路由](#model-routing) · [生态协同](#ecosystem) · [文档](#docs)

<p>
  <a href="https://github.com/xixihhhh/ai-short-drama-skill/actions/workflows/ci.yml"><img src="https://github.com/xixihhhh/ai-short-drama-skill/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/xixihhhh/ai-short-drama-skill/releases/latest"><img src="https://img.shields.io/github/v/release/xixihhhh/ai-short-drama-skill?style=flat-square&amp;color=7c3aed" alt="Release"></a>
  <a href="skills/dramake/SKILL.md"><img src="https://img.shields.io/badge/Skill-v1.0.0-2563eb?style=flat-square" alt="Skill v1.0.0"></a>
  <a href="README.md"><img src="https://img.shields.io/badge/docs-English%20%7C%20简体中文-0891b2?style=flat-square" alt="English and Simplified Chinese"></a>
  <a href="#modular-skills"><img src="https://img.shields.io/badge/agents-Codex%20%7C%20Claude_Code%20%7C%20OpenClaw%20%7C%20WorkBuddy-f97316?style=flat-square" alt="Codex, Claude Code, OpenClaw, and WorkBuddy"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111827?style=flat-square" alt="MIT License"></a>
</p>

<br>

<img src="assets/dramake-cover.png" alt="Dramake 从文字、剧本、分镜到 AI 短剧成片" width="100%">

</div>

> Dramake 不是提示词合集。它把故事、角色与道具母版、空间走位、模型路由、声音、预算、防“水片”质检和剪辑交付放进同一条可追踪的生产线，让结果更像一部影片，而不是一堆互不相干的小视频。

可用于 **Codex**、**Claude Code**、**OpenClaw**、**WorkBuddy** 及其他支持 `SKILL.md` / Agent Skills 的智能体。面向抖音、红果短剧、视频号、快手、B站、TikTok、YouTube 等渠道，同时支持横屏（`16:9`）与竖屏（`9:16`）独立构图与交付；覆盖真人短剧、独立短片、单元剧、连续剧、萌宠、拟人奇幻、动画/漫剧、UGC 与品牌剧情。执行平台、API、MCP 和模型入口始终由用户选择。

## 随包样片：《末班信》（*The Last Letter*）

[![《末班信》三镜头竖屏分镜图](examples/last-letter/media/storyboard.webp)](examples/last-letter/media/last-letter.mp4)

**[播放 / 下载《末班信》（8 秒 9:16 竖屏样片）](examples/last-letter/media/last-letter.mp4?raw=true)** · [复现步骤](examples/last-letter/README.md) · [中文 SRT](skills/dramake/assets/examples/last-letter/last-letter.zh.srt) · [英文 SRT](skills/dramake/assets/examples/last-letter/last-letter.en.srt) · [剪辑时间表](skills/dramake/assets/examples/last-letter/edit-timeline.csv)

随 Skill 包内置原创三镜头 8 秒竖屏短片、分镜图、中英文 SRT 与场景切点对照表，克隆仓库后即可零外部 API 离线体验 `check_export.py`、PySceneDetect 硬切核对、`render_roughcut.py` 与字幕交接。

<a id="quick-start"></a>

## 1 分钟上手

安装完整主 Skill（或按需挑选下方 9 个轻量模块化子 Skill）：

```bash
# 中文默认完整主 Skill
npx skills add xixihhhh/ai-short-drama-skill --skill dramake

# 或安装英文优先完整入口
npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en
```

然后把文字故事直接交给 Agent：

```text
使用 Dramake，把下面的故事做成 90 秒真人家庭短剧。
先检查剧情是否让普通观众看得懂，再输出剧本、角色与道具母版、空间走位、分镜、
模型与费用路线、配音方案和质检标准。抖音版 9:16，交付 720p。
在父段通过剧情、身份、物理和声音检查前，不要生成依赖它的下一段。
```

你也可以只从任意局部环节切入：小说改编、故事诊断、修站桩对白、统一声线、离线粗剪预览、核对成片切点，或只修复一个失败镜头。

<a id="modular-skills"></a>

## 10 个模块化 Skill 与 Agent 兼容

既可以一键安装完整 `dramake`，也可以按场景组合安装 9 个职责单一的轻量模块化子 Skill：

| Skill | 专注能力 | 安装命令 |
|---|---|---|
| [`dramake`](skills/dramake/SKILL.md) | 完整导演生产线（中文默认，内置 `SKILL.en.md` 镜像） | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake` |
| [`dramake-en`](skills/dramake-en/SKILL.md) | 完整导演生产线的英文默认入口 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en` |
| [`dramake-novel-adapt`](skills/dramake-novel-adapt/SKILL.md) | 小说 / 网文 IP / 梗概 → 单集节拍、钩子结构与系列记忆 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-novel-adapt` |
| [`dramake-character-bible`](skills/dramake-character-bible/SKILL.md) | 角色、重复道具、声线圣经与参考资产依赖图 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-character-bible` |
| [`dramake-storyboard`](skills/dramake-storyboard/SKILL.md) | 双时间尺度生成段、空间地图走位、镜头计划与提示词编译 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-storyboard` |
| [`dramake-seedance25`](skills/dramake-seedance25/SKILL.md) | Seedance 2.5 多模态参考、15–30 秒原生对白与局部编辑/续写路由 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-seedance25` |
| [`dramake-wan3`](skills/dramake-wan3/SKILL.md) | Wan 3.0 / 3.0 Prime 20–30 秒长段与 R2V 多人原生对白路由 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-wan3` |
| [`dramake-minimax-h3`](skills/dramake-minimax-h3/SKILL.md) | MiniMax H3 / H3 Max 高运动重点镜头、冲击峰与首尾帧桥接路由 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-minimax-h3` |
| [`dramake-anti-slop-review`](skills/dramake-anti-slop-review/SKILL.md) | 四门防“水片”验收：物理/连续性/喜剧可读性/盲评与交付清理 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-anti-slop-review` |
| [`dramake-delivery-qa`](skills/dramake-delivery-qa/SKILL.md) | 导出预检、场景切点比对、粗剪/HTML/EDL/剪映与 `shot-manifest.json` 交付 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-delivery-qa` |

### 多客户端安装方式

| Agent / 客户端 | 原生分发清单 | 建议安装 |
|---|---|---|
| **OpenAI Codex** | 标准 `skills/*/SKILL.md` | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake` |
| **Claude Code** | [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) | 添加插件市场 `xixihhhh/ai-short-drama-skill`，或复制 `skills/*` 到 `.claude/skills/` |
| **OpenClaw / ClawHub** | [`.clawhub/manifest.json`](.clawhub/manifest.json) | 通过 ClawHub 清单安装，或复制 `skills/*` 到 OpenClaw Skills 目录 |
| **WorkBuddy 及其他客户端** | 内置安装包 [`dist/dramake.skill`](dist/dramake.skill?raw=true) | 下载 `dist/dramake.skill` 或直接导入 `skills/dramake` 目录 |

兼容 Skill 不等于自动赠送付费视频算力。Agent 仍连接用户自选的网页、API、MCP 或本地模型；Dramake 提供导演、状态、路由、预算、质检与交付工具链。

<a id="v1-toolchain"></a>

## v1.0.0 本地生产与交付工具链

以下脚本全部仅需本地 Python 3（媒体检查/粗剪需本机 FFmpeg/ffprobe），**零外部付费 API 依赖**：

| 工具脚本 | 作用 | 示例命令 |
|---|---|---|
| **`init_project.py`** | 按任务深度（`script` / `pack` / `full`）脚手架初始化目录，默认 `--clean-deliverable` 隔离 `deliverables/` 与 `qa/`，并用 `--clean-script` 剥离交付剧本里的内部自检表 | `python3 scripts/init_project.py my-drama --scope pack --lang zh --clean-deliverable` |
| **`estimate_cost.py`** | 付费调用前从 `cost-plan.csv` 核算预期与上限请求数及费用 | `python3 scripts/estimate_cost.py skills/dramake/assets/templates/cost-plan.csv` |
| **`render_roughcut.py`** | 离线输出可播放粗剪 MP4、交互式 HTML 分镜审阅板、CMX 3600 EDL、剪映草稿（`draft_content.json`）及统一 `shot-manifest.json`（`schema_version: "1.0"`） | `python3 scripts/render_roughcut.py --timeline edit-timeline.csv --out-dir dist-review/` |
| **`validate_plan.py`** | 13 份生产模板跨文件校验；开启 `--delivery` 后实测本地媒体、验收源区间、变速、成对溶解与 `output_sha256` 完整性 | `python3 scripts/validate_plan.py --delivery --timeline edit-timeline.csv --jobs generation-jobs.csv --candidates candidate-scorecard.csv` |
| **`check_export.py`** | 发布前离线成片预检：旋转/SAR 显示画幅、必备音轨、UTF-8 SRT 时间范围，以及 PySceneDetect 场景表对比 `edit-timeline.csv` 查漏剪/多剪 | `python3 skills/dramake/scripts/check_export.py final.mp4 --layout portrait --require-audio --srt final.zh.srt --scene-list scenes.csv --edit-timeline edit-timeline.csv` |
| **`reference_frames.py`** | 生成覆盖首尾的分页 12 帧带逐格时间码审阅图，以及按最终解码帧提取尾帧 | `python3 skills/dramake/scripts/reference_frames.py sheets clip.mp4 review.jpg` |

## 它和同类方案有什么不同

| 常见同类方案 | 常见结果 | Dramake 的区别 |
|---|---|---|
| **视频提示词库** | 能写单镜头，但不维护整片状态 | 同时维护剧情、人物知识、服装、道具、动作阶段、声线和声音边界 |
| **一键文生视频平台** | 模型、费用与修复路径被平台决定 | 服务商中立；模型、入口、质量档和付费授权分别选择 |
| **逐镜头 5 秒批量硬拼** | 片段很多，最后像素材拼盘 | 区分 8–30 秒长 `generation_block` 与 2–8 秒短 `edit_beat`，少外缝高节奏 |
| **只锁人脸的连续性方案** | 脸相似，服装、手机、道具和声线仍漂移 | 长期母版 + 短期验收状态 + 每个维度唯一权威参考 |
| **所有镜头一次并行生成** | 上游已经错了，下游继续复制错误 | 独立准备可并行；依赖剧情段必须等父段实证验收后解锁 |
| **只看单帧清晰度** | 画面漂亮，但剧情看不懂、声音像拼接 | 剧情、身份/画风、物理/连续性、声音四道独立门禁 |
| **选“高级档”直接批量付费** | 重试与花费失控 | 质量档不等于消费许可；预算、上传、候选和停止条件单独授权 |

<a id="workflow"></a>

## 从文字到成片

| 阶段 | Dramake 做什么 | 通过条件 |
|---|---|---|
| **01 故事** | 从文字提取主角、欲望、阻碍、升级、铺垫与反转 | 冷观众能说清目标、主动选择与结果 |
| **02 记忆与母版** | 锁角色、服装、重复道具、文字图层、声线与跨集事实/人物知识 | 每个维度一个权威参考；无时间线或知识冲突 |
| **03 空间与导演设计** | 编排地点锚点、走位路径、导演意图、价值变化、节拍与运镜 | 每个动作有可达路径；每个镜头能回答“为什么这样拍” |
| **04 能力路由** | 核实实时 schema，在 Wan 3、Seedance 2.5、MiniMax H3、Kling 3 Omni 或本地模型间按能力选路 | 质量档与付费授权明确分离 |
| **05 幂等执行** | 用指纹和 `idempotency_key` 提交、轮询、恢复 `unknown` 超时并保留候选谱系 | 不重复付费；每条素材可回溯请求上下文 |
| **06 防“水片”验收** | 抽帧接触表、慢放物理接触、静音喜剧可读性与 ASR/人工 A/B 听音 | 父段实证验收后才解锁依赖段 |
| **07 粗剪与交付** | 通过 `--delivery` 核验，导出粗剪 / HTML 分镜板 / EDL / 剪映 / `shot-manifest.json`，执行 `check_export.py` | 画面、剧情、声音、切点与字幕全部过门 |

<a id="model-routing"></a>

## 模型路由，不绑定平台

每次执行前核实当前入口的时长、参考上限、原生音频开关、分辨率、价格与保存规则。下表是能力优先的测试起点，不是永久排名。

| 模型系列 | 优先测试任务 | 关键约束与注意事项 |
|---|---|---|
| **Wan 3 / 3.0 Prime** | 20–30 秒多节拍长段、R2V 多角色原生对白、720p/1080p 经济/均衡档 | R2V 与首尾帧互斥；参考视频占 30 秒总时长预算；严查后半段漂移 |
| **Seedance 2.5** | 高价值 15–30 秒多模态对白、参考声线延续与局部 `edit`/`extend` 定点修复 | 每条参考只担单一职责防止过载；抑制非叙事配乐 |
| **Seedance 2.0 / Fast** | 4–15 秒均衡转场/对白（`2.0`）与低成本预演/备选（`2.0 Fast`） | 长片外缝更多；Fast 进终片仍须严格验收 |
| **MiniMax H3 / H3 Max** | 4–15 秒高运动重点镜头、冲击峰值、选择性最高 2K 与强首尾帧桥接 | 集中预算给 Hero Insert，不必铺满普通镜头 |
| **Kling 3 Omni** | 5–15 秒元素绑定、内部多镜头编排与首尾关键帧桥接 | 聚合入口参数子集差异大；控制子镜头负载并验收内部切镜 |
| **LTX-2.5（自托管）** | 本地首帧音画同出试拍（LTX-2.x Community License） | 先做单镜头 A/B 试拍并记录显存、耗时与开口/闭嘴锁再决定放量 |
| **KittenTTS 2 Mini（CPU）** | 零云端 CPU 本地旁白试配，支持法/德/日等 16 种语言 | 使用 int4 权重并放到独立旁白轨；普通话需另选中文模型 |

无密钥示例模型卡：[`model-card.wan3.example.yaml`](skills/dramake/assets/templates/model-card.wan3.example.yaml) · [`model-card.seedance25.example.yaml`](skills/dramake/assets/templates/model-card.seedance25.example.yaml)。

<a id="ecosystem"></a>

## 生态协同飞轮与 MCP 桥接

Dramake 通过 [`mcp-bridges.md`](skills/dramake/references/mcp-bridges.md) 与统一 `shot-manifest.json`（`schema_version: "1.0"`）和同生态开源工具与本地 FFmpeg 打通：

- **[ClipForge (`clipforge-mcp`)](https://github.com/xixihhhh/clipforge)** — 将 Dramake 产出的品牌/带货分镜与锁定商品图直接接入零密钥素材 + 配音 + FFmpeg 合成，快速产出卖货成片或 A/B 版本。
- **[HotClip (`hotclip-mcp`)](https://github.com/xixihhhh/hotclip)** — 将 Dramake 成品剧集交给本地 ASR 转写（SenseVoice / Paraformer / FireRedASR / Qwen3-ASR）、AI 找爆点切片、9:16 竖屏重排与可编辑双语 SRT 导出。
- **`ffmpeg-skill` 与主流剪辑软件** — 把 `shot-manifest.json`、CMX 3600 EDL、剪映草稿交给本机 FFmpeg（`-16 LUFS` 响度、J/L cut 分轨混音、横竖屏双母版）、剪映、OpenCut 或 DaVinci Resolve 继续精剪。

## 完整示例（6 套清单与样片包）

| 示例项目 | 适合查看的能力 |
|---|---|
| [《末班信》（*The Last Letter*）](examples/last-letter/README.md) | 随包 8 秒 9:16 样片、分镜图、中英文 SRT、PySceneDetect 切点核对与 HotClip/OpenCut 交接 |
| [剪辑交接示例](examples/edit-handoff/README.md) | 36 秒本地实媒 `--delivery` 核验、`output_sha256`、分页时间码图与尾帧提取 |
| [90 秒真人家庭短剧](examples/live-action-90s/README.md) | 真人表演、因果转折、对白路由与费用预算 |
| [90 秒宠物独立短片](examples/standalone-90s/README.md) | 写实材质、物种动作与接触物理 |
| [单元剧](examples/anthology-episode/README.md) | 固定角色与世界规则，每集独立回报 |
| [连续短剧](examples/serialized-episode/README.md) | 跨集关系、人物知识、道具与季线状态 |

清单类示例只展示生产计划，不会把未验收的模型输出冒充成已完成影片。

<a id="docs"></a>

## 文档与本地校验

| 入口 | 用途 |
|---|---|
| [中文主 Skill](skills/dramake/SKILL.md) · [English Skill](skills/dramake/SKILL.en.md) | 完整工作流、十条铁律与触发说明 |
| [导演、镜头与节奏](skills/dramake/references/directing-camera-and-pacing.md) | 导演意图、运镜合同、内部切镜与节奏曲线 |
| [喜剧可读性与动画化表演](skills/dramake/references/comedy-and-animated-performance.md) | 宏观反转、静音笑点合同、反应停顿与混合拟人表演 |
| [角色、声线与道具锁](skills/dramake/references/identity-voice-and-reference-locks.md) · [重复道具圣经](skills/dramake/assets/templates/prop-bible.md) | 人物、服装、重复道具、后期文字图层与参考权威 |
| [空间地图与走位](skills/dramake/references/spatial-blocking-and-world-state.md) · [系列记忆](skills/dramake/references/series-memory-and-source-adaptation.md) | 地点锚点、镜面/巨物尺度、长篇切片与人物知识 |
| [模型路由](skills/dramake/references/model-router.md) · [费用授权](skills/dramake/references/authorization-and-batch.md) | 运行时 schema 解析、可替换模型卡、预算上限与停止条件 |
| [物理与失败模式](skills/dramake/references/physics-and-failure-modes.md) · [QA 修复](skills/dramake/references/qa-and-repair.md) | 接触物理、运动向量、候选盲评与最小修复 |
| [任务恢复与候选谱系](skills/dramake/references/production-operations-and-recovery.md) · [剪辑与发布](skills/dramake/references/editing-delivery-and-release.md) | 幂等键、超时找回、可编辑交付与导出预检 |
| [MCP 桥接与 `shot-manifest.json`](skills/dramake/references/mcp-bridges.md) | `clipforge-mcp`、`hotclip-mcp`、`ffmpeg-skill` 配置与 v1.0 契约 |
| [匿名实测记录](benchmarks/tested-observations.md) · [验证报告](evals/benchmark-report.md) | 带日期实测观察（含 2026-12 更新）、30 项评估用例与证据边界 |

<details>
<summary><strong>本地校验命令（与 GitHub Actions CI 一致）</strong></summary>

```bash
python3 scripts/validate_plan.py \
  --continuity skills/dramake/assets/templates/continuity-ledger.csv \
  --block-manifest skills/dramake/assets/templates/block-manifest.csv \
  --shot-plan skills/dramake/assets/templates/shot-plan.csv \
  --voice-bible skills/dramake/assets/templates/voice-bible.csv \
  --audio-continuity skills/dramake/assets/templates/audio-continuity.csv \
  --cost skills/dramake/assets/templates/cost-plan.csv \
  --coverage skills/dramake/assets/templates/coverage-plan.csv \
  --spend skills/dramake/assets/templates/spend-ledger.csv \
  --jobs skills/dramake/assets/templates/generation-jobs.csv \
  --spatial skills/dramake/assets/templates/spatial-plan.csv \
  --story-memory skills/dramake/assets/templates/story-memory.csv \
  --candidates skills/dramake/assets/templates/candidate-scorecard.csv \
  --timeline skills/dramake/assets/templates/edit-timeline.csv

python3 -m unittest discover -s tests -v
python3 scripts/check_bilingual.py
python3 scripts/package_skill.py --verify
```

</details>

## 安装、贡献与许可

- 下载[当前分支安装包](dist/dramake.skill?raw=true)，或选择[已发布版本](https://github.com/xixihhhh/ai-short-drama-skill/releases)。
- 提交失败案例或模型兼容信息：[Issues](https://github.com/xixihhhh/ai-short-drama-skill/issues)
- 阅读：[贡献指南](CONTRIBUTING.md) · [更新日志](CHANGELOG.md) · [引用信息](CITATION.cff)
- 许可证：[MIT](LICENSE)

<div align="center">

**从文字开始。用证据验收。把片段变成作品。**

</div>
