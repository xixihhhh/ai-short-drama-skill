<!-- Open AI Video Suite -->
> 给 AI Agent：请先阅读 [install.md](install.md)

<div align="center">

**[Hub](https://xixihhhh.github.io/) · [HotClip](https://github.com/xixihhhh/hotclip) · **Dramake** · [ClipForge](https://github.com/xixihhhh/clipforge)** — *Open AI Video Suite*

<p>
  <img src="docs/brand/icon.svg" alt="Dramake" width="64" height="64">
</p>

# Dramake

**[15 秒连续性挑战 · 故意放错银钥匙查穿帮](https://xixihhhh.github.io/ai-short-drama-skill/continuity-lab.html?lang=zh)** · **[动态分镜实验室 · 在线播放并一键导出离线故事板](https://xixihhhh.github.io/ai-short-drama-skill/animatic-lab.html?lang=zh)**

### 在生成视频之前，检查两集短剧能否接得上

Dramake 提供导演级 Agent Skill 套件与零依赖本地 MCP 服务。离线即可校验剧本与分镜，使用自有或示例素材拼出粗剪原型。生成新画面需要自备模型或服务商账号，成片仍需审片。

**[English](README.md) | [简体中文](README.zh-CN.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | [Español](README.es.md)**

**[在线演示官网](https://xixihhhh.github.io/ai-short-drama-skill/zh.html)** · [30秒体验](#quick-try) · [快速安装](#quick-start) · [12个Skill](#modular-skills) · [MCP与工具链](#toolchain) · [6大示例包](#examples) · [评测说明](docs/evaluation.zh-CN.md) · [生态协同](#ecosystem)

<p>
  <a href="https://github.com/xixihhhh/ai-short-drama-skill/actions/workflows/ci.yml"><img src="https://github.com/xixihhhh/ai-short-drama-skill/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/xixihhhh/ai-short-drama-skill/releases/latest"><img src="https://img.shields.io/github/v/release/xixihhhh/ai-short-drama-skill?style=flat-square&amp;color=7c3aed" alt="Release"></a>
  <a href="skills/dramake/SKILL.md"><img src="https://img.shields.io/badge/Skill-v1.7.2-2563eb?style=flat-square" alt="Skill v1.7.2"></a>
  <a href="mcp/README.md"><img src="https://img.shields.io/badge/MCP-9_Tools_Zero--Dep-14b8a6?style=flat-square" alt="MCP 9 Tools Zero-Dep"></a>
  <a href="skills.sh.json"><img src="https://img.shields.io/badge/skills.sh-dramake-6366f1?style=flat-square" alt="skills.sh"></a>
  <a href="https://xixihhhh.github.io/ai-short-drama-skill/zh.html"><img src="https://img.shields.io/badge/在线官网-GitHub_Pages-10b981?style=flat-square" alt="在线演示官网"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111827?style=flat-square" alt="MIT License"></a>
</p>

<br>

[![Dramake 在线交互式动态分镜实验室与 14 模型路由工作台](docs/assets/hero-studio.png)](https://xixihhhh.github.io/ai-short-drama-skill/animatic-lab.html?lang=zh)

*零上传在线 **动态分镜与 14 模型路由工作台**（`docs/animatic-lab.html`）：实时呈现前 3 秒钩子评分、集尾悬念、镜头时长折线热力图、角色出场占比、SVG 运镜箭头与单镜模型路由。*

<br>

[![由 scripts/animatic_builder.py 实跑生成的离线 HTML5 动态分镜故事板预览](docs/assets/animatic-preview.gif)](https://xixihhhh.github.io/ai-short-drama-skill/animatic-lab.html?lang=zh)

*由 `python3 scripts/animatic_builder.py` 实跑生成的零外链离线暗色故事板：6 镜串联（`WS`/`OTS`/`MS`/`INS`/`CU`/`ECU`）、动态运镜箭头、`dialogues.v1.json` 同步对白与连续性校验状态。*

<br>

<a href="https://xixihhhh.github.io/ai-short-drama-skill/zh.html#sample"><img src="assets/last-letter-preview.gif" alt="《末班信》8秒 9:16 随包样片动图预览" width="520"></a>

**[在官网观看高清有声版](https://xixihhhh.github.io/ai-short-drama-skill/zh.html#sample)** · **[下载 MP4（8 秒 9:16）](examples/last-letter/media/last-letter.mp4?raw=true)** · [复现步骤](examples/last-letter/README.md) · [中文 SRT](skills/dramake/assets/examples/last-letter/last-letter.zh.srt) · [英文 SRT](skills/dramake/assets/examples/last-letter/last-letter.en.srt)

</div>

> Dramake 不是提示词合集。它把故事、角色与道具母版、空间走位、模型路由、声音、预算、防“水片”质检和剪辑交付放进同一条可追踪的生产线，让结果更像一部影片，而不是一堆互不相干的小视频。

可用于 **Claude Code**、**OpenAI Codex**、**Cursor**、**OpenClaw**、**WorkBuddy** 及其他支持 `SKILL.md` / Agent Skills 或 MCP stdio 服务的智能体。面向抖音、红果短剧、视频号、快手、B站、TikTok、YouTube 等渠道，同时支持横屏（`16:9`）与竖屏（`9:16`）独立构图与交付；覆盖真人短剧、独立短片、单元剧、连续剧、萌宠、拟人奇幻、动画/漫剧、UGC 与品牌剧情。执行平台、API、MCP 和模型入口始终由用户选择。

[运行 14 套活跃分镜预设](skills/dramake/references/model-storyboards.md)，检查 HappyWan（Wan 4.0，45s/70 参考旗舰）、Seedance 2.6 / Flash、MAGI-2（Apache-2.0）/ MAGI-2.5、Meta Muse Video 2、Veo 3.1、Vidu Q3、Lightricks LTX-2.5 Fast / Pro、LTX-2、Wan 3.0、Kling 4.5、MiniMax H3 的镜头参数与 `license_tier` 商用许可等级，并自动拦截已停服的 Sora API。发现穿帮时可[生成修复 Patch 并在副本上复验](skills/dramake/references/episode-continuity.md#审阅并应用修复-patch)。

### 零上传在线试玩 & 统一制片生态

无需上传素材、无需 API Key，浏览器直接体验整套 Open AI Video Suite：

| 在线实验室 / 生态总台 | 零上传即刻体验 |
|---|---|
| **[CutStudio](https://xixihhhh.github.io/cutstudio/)** | 统一 AI 制片总台，一键串联短剧导演、切片、带货工厂与非编工具 |
| **[BeatDeck](https://xixihhhh.github.io/beatdeck/)** | 无代码卡点动态视频引擎，浏览器直出踩点视觉成片 |
| **[CutBridge Inspector](https://xixihhhh.github.io/cutbridge/inspector.html)** | 零上传时间线诊断台（OTIO / FCPXML / Premiere / 剪映工程体检） |
| **[MCPTape SkillGate](https://xixihhhh.github.io/mcptape/skill-audit.html)** | Skill / MCP 安全与工具 `annotations` 浏览器审计台 |
| **[ClipForge 交互画廊](https://xixihhhh.github.io/clipforge/gallery.html)** | 10 款带货动效贴片卡与多平台安全区在线交互实验室 |
| **[HotClip 15 秒审片挑战](https://xixihhhh.github.io/hotclip/review-challenge.html)** | 实测锁剪点改字幕与旧批准拦截的浏览器互动实验 |

<a id="quick-try"></a>

## 30 秒零 API 离线体验

无需任何云端 API Key 或付费额度，仅需本机 Python 3 与 FFmpeg。在 [`examples/quick-try/subtitles.srt`](examples/quick-try/subtitles.srt) 改一行台词，或在 [`examples/quick-try/edit-timeline.csv`](examples/quick-try/edit-timeline.csv) 改一个切点，然后执行一条命令：

```bash
python3 scripts/render_roughcut.py \
  --timeline examples/quick-try/edit-timeline.csv \
  --out-dir /tmp/dramake-try
```

直接用浏览器打开 `/tmp/dramake-try/storyboard.html` 即可看到变化：
- **9:16 离线手机框播放器**：直接播放同目录生成的 `roughcut.mp4`，带实时同步字幕与时间码；
- **平台安全区遮罩开关**：一键切换抖音 / TikTok / Reels / Shorts 安全区，检查字幕与人脸是否撞 UI 栏；
- **「一键复制修改指令给 Agent」**：逐镜标记 Revise / Retake 与修改意见，自动合成结构化修复指令粘贴给智能体；
- 同步产出可编辑 `edit.edl`、`jianying/` 剪映草稿与跨仓统一 `shot-manifest.json`（`schema_version: "1.0"`）。

完整步骤见 [`examples/quick-try/README.md`](examples/quick-try/README.md)。

**[校验跨集连续性](skills/dramake/references/episode-continuity.md)** · 核对服装、伤痕、道具和说话人。粗剪时同时生成 `dialogues.v1.json`，把一整句跨镜台词连同固定 ID 交给 RevCut 和 CutBridge。

<a id="quick-start"></a>

## 1 分钟上手与多端安装

| 客户端 / 生态 | 原生分发清单 | 一键安装 / 启动命令 |
|---|---|---|
| **通用 CLI（`skills.sh`）** | [`skills.sh.json`](skills.sh.json) | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake` |
| **Claude Code** | [`.claude-plugin/marketplace.json`](.claude-plugin/marketplace.json) + [`plugin.json`](.claude-plugin/plugin.json) | `/plugin marketplace add xixihhhh/ai-short-drama-skill` 后执行 `/plugin install dramake@dramake` |
| **OpenAI Codex** | [`.agents/plugins/marketplace.json`](.agents/plugins/marketplace.json) + [`.codex-plugin/plugin.json`](.codex-plugin/plugin.json) | `codex plugin add xixihhhh/ai-short-drama-skill` |
| **Cursor** | [`.cursor-plugin/marketplace.json`](.cursor-plugin/marketplace.json) + [`plugin.json`](.cursor-plugin/plugin.json) | `/add-plugin xixihhhh/ai-short-drama-skill` |
| **OpenClaw / ClawHub** | [`.clawhub/manifest.json`](.clawhub/manifest.json) | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake` |
| **本地 MCP（`dramake-mcp`）** | [`mcp/server.json`](mcp/server.json) + [`mcp/dramake_mcp.py`](mcp/dramake_mcp.py) | `python3 mcp/dramake_mcp.py`（标准 stdio JSON-RPC 2.0，零第三方依赖） |
| **WorkBuddy / 离线导入** | [`dist/dramake.skill`](dist/dramake.skill?raw=true) · [`plugin.json`](plugin.json) | 下载 `dist/dramake.skill`（< 300 KB）或直接导入 `skills/dramake/` |

面向 AI Agent 的完整安装与排错手册：**[`install.md`](install.md)**。

### 1 分钟直接复制的导演 Brief

安装完成后直接发给 Agent：

```text
使用 Dramake，把下面的故事做成 90 秒真人家庭短剧。
先检查剧情是否让普通观众看得懂，再输出剧本、角色与道具母版、空间走位、分镜、
模型与费用路线、配音方案和质检标准。抖音版 9:16，交付 720p。
在父段通过剧情、身份、物理和声音检查前，不要生成依赖它的下一段。
```

你也可以只从任意局部环节切入：小说改编、故事诊断、修站桩对白、统一声线、离线粗剪预览、核对成片切点，或只修复一个失败镜头。

<a id="modular-skills"></a>

## 12 个独立可用模块化 Skill

既可以一键安装完整 `dramake`，也可以单独安装任意 1 个**自包含、无断链**的轻量模块化子 Skill：

| Skill | 专注能力 | 独立安装命令 |
|---|---|---|
| [`dramake`](skills/dramake/SKILL.md) | 完整导演生产线（中文默认 + `SKILL.en.md` + 24 篇参考库 + 离线脚本） | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake` |
| [`dramake-en`](skills/dramake-en/SKILL.md) | 完整导演生产线的英文默认独立入口 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en` |
| [`dramake-novel-adapt`](skills/dramake-novel-adapt/SKILL.md) | 小说 / 网文 IP / 梗概 → 单集节拍、钩子结构与系列记忆 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-novel-adapt` |
| [`dramake-character-bible`](skills/dramake-character-bible/SKILL.md) | 角色、重复道具、声线圣经与参考资产依赖图 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-character-bible` |
| [`dramake-storyboard`](skills/dramake-storyboard/SKILL.md) | 双时间尺度生成段、空间地图走位、镜头计划与提示词编译 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-storyboard` |
| [`dramake-seedance25`](skills/dramake-seedance25/SKILL.md) | Seedance 2.5 多模态参考、15–30 秒原生对白与局部编辑/续写路由 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-seedance25` |
| [`dramake-wan3`](skills/dramake-wan3/SKILL.md) | HappyWan（Wan 4.0，2–45 秒/70 参考/30+ 语种方言）与 Wan 3.0 长段 R2V 对白路由 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-wan3` |
| [`dramake-minimax-h3`](skills/dramake-minimax-h3/SKILL.md) | MiniMax H3 / H3 Max 高运动重点镜头、冲击峰与首尾帧桥接路由 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-minimax-h3` |
| [`dramake-magi2`](skills/dramake-magi2/SKILL.md) | Sand.ai MAGI-2（482B MoE，20 参考）与 MAGI-2.5（70 参考、`video_edit`/`video_extend`）1080p 25fps 多镜切镜路由 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-magi2` |
| [`dramake-muse2`](skills/dramake-muse2/SKILL.md) | Meta Muse Video 2 4–30 秒对白表演、`continue-video` 与原生 720p 外部超分守门 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-muse2` |
| [`dramake-anti-slop-review`](skills/dramake-anti-slop-review/SKILL.md) | 四门防“水片”验收：物理/连续性/喜剧可读性/盲评与交付清理 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-anti-slop-review` |
| [`dramake-delivery-qa`](skills/dramake-delivery-qa/SKILL.md) | 导出预检、场景切点比对、粗剪/HTML/EDL/剪映与 `shot-manifest.json` 交付 | `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-delivery-qa` |

兼容 Skill 不等于自动绑定或赠送付费视频算力；Agent 始终连接用户自选的网页、API、MCP 或本地模型。

<a id="toolchain"></a>

## 本地离线工具链与零依赖 MCP 服务

以下脚本全部仅需本机 Python 3 标准库（媒体检查/粗剪需本机 FFmpeg/ffprobe），**零外部付费 API 依赖**，并同步通过 **[`dramake-mcp`](mcp/README.md)**（`python3 mcp/dramake_mcp.py`，零第三方 pip 包）以标准 stdio JSON-RPC 2.0 协议暴露全部 9 个工具：

| CLI 脚本 & MCP 工具 | 作用 | 可直接运行命令 |
|---|---|---|
| **`init_project.py`** · `init_project` | 按任务深度（`script` / `pack` / `full`）脚手架初始化目录，隔离 `deliverables/` 与 `qa/`，剥离交付剧本里的自检表（`--clean-script`） | `python3 scripts/init_project.py my-drama --scope pack --lang zh --clean-deliverable` |
| **`validate_plan.py`** · `validate_plan` | 13 份生产模板跨文件校验；开启 `--delivery` 实测本地媒体、验收源区间、变速、成对溶解与 `output_sha256` 完整性 | `python3 scripts/validate_plan.py --delivery --timeline skills/dramake/assets/examples/edit-handoff/edit-timeline.csv --jobs skills/dramake/assets/examples/edit-handoff/generation-jobs.csv --candidates skills/dramake/assets/examples/edit-handoff/candidate-scorecard.csv` |
| **`validate_plan.py`** · `validate_plan` | 按模型校验镜头参数并编排提示词。 | `python3 scripts/validate_plan.py --model-shots skills/dramake/assets/examples/model-shots.json --report-json -` |
| **`validate_plan.py`** · `continuity_patch` | 生成单镜修复指令。冲突样例预期退出码为 1。 | `python3 scripts/validate_plan.py --continuity-bible skills/dramake/assets/examples/continuity-conflicts.json --continuity-patch output/repair.json` |
| **`estimate_cost.py`** · `estimate_cost` | 付费调用前从 `cost-plan.csv` 核算最佳/预期/上限请求数与费用 | `python3 scripts/estimate_cost.py skills/dramake/assets/templates/cost-plan.csv` |
| **`render_roughcut.py`** · `render_roughcut` | 一条 `--out-dir` 命令产出 `roughcut.mp4`、离线手机框审片页 `storyboard.html`（安全区 + 一键复制修改指令）、`edit.edl`、`jianying/` 与 `shot-manifest.json` v1.0 | `python3 scripts/render_roughcut.py --timeline examples/quick-try/edit-timeline.csv --out-dir /tmp/dramake-try` |
| **`check_export.py`** · `check_export` | 发布前离线成片预检：旋转/SAR 显示画幅、必备音轨、UTF-8 SRT 时间范围，以及 PySceneDetect 场景表对比 `edit-timeline.csv` 查漏剪/多剪 | `python3 scripts/check_export.py examples/last-letter/media/last-letter.mp4 --layout portrait --require-audio --srt skills/dramake/assets/examples/last-letter/last-letter.zh.srt --scene-list skills/dramake/assets/examples/last-letter/scenes.csv --edit-timeline skills/dramake/assets/examples/last-letter/edit-timeline.csv` |
| **`reference_frames.py`** · `reference_frames` | 生成覆盖首尾的分页 12 帧带逐格时间码审阅图，以及按最终解码帧提取尾帧 | `python3 scripts/reference_frames.py sheets skills/dramake/assets/examples/edit-handoff/reference.mp4 /tmp/review.jpg` |
| **`animatic_builder.py`** · `build_animatic_preview` | 零外链生成单文件离线 HTML5 动态分镜故事板：含 SVG 构图框与推/拉/摇/移/跟/甩镜箭头、同步字幕、Hook-3s 评分、集尾悬念、时长折线热力图与角色占比 | `python3 scripts/animatic_builder.py output/shot-manifest.json --dialogues output/dialogues.v1.json --output /tmp/animatic.html` |
| **`budget_router.py`** · `optimize_episode_budget` | 面向 10–80 镜整集短剧，按用户可配置参考单价（支持 `--rates` 覆盖）在 14 模型（HappyWan 45s 旗舰、Seedance 2.6/Flash、MAGI-2 Apache-2.0/2.5、Muse Video 2、Veo 3.1、Vidu Q3、Lightricks LTX-2.5 Fast/Pro & LTX-2、Wan 3.0、Kling 4.5、MiniMax H3）与本地素材间分层路由，支持 `--commercial-safe-only` 商用安全过滤、>30s–45s 长对白免拆镜、拦截已退役 Sora、超限镜精确等和拆镜，并按平台官方 Model ID 与 `license_tier` 导出 ClipForge / MuxGate / NodeReel 生产包 | `python3 scripts/budget_router.py examples/live-action-90s/shot-plan.csv --strategy balanced --commercial-safe-only --output-bundle-dir /tmp/budget-bundle` |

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
| **07 粗剪与交付** | 通过 `--delivery` 核验，导出粗剪 / 手机框审片页 / EDL / 剪映 / `shot-manifest.json`，执行 `check_export.py` | 画面、剧情、声音、切点与字幕全部过门 |

<a id="model-routing"></a>

## 模型路由，不绑定平台

每次执行前核实当前入口的时长、参考上限、原生音频开关、分辨率、价格与保存规则。

| 模型系列 | 优先测试任务 | 关键约束与注意事项 |
|---|---|---|
| **HappyWan（Wan 4.0）** | 单次最高 **45 秒**连续长对白一镜到底（`happywan` / `alibaba/happywan` / `alibaba/happy-wan/text-to-video`）、30+ 语种方言、70 参考（50/10/10）与 `video_edit`/`video_extend` | `480p/720p/1080p` 24fps、25,000 字符上限；>30s–45s 免拆镜；按入口映射 DashScope/OpenRouter/fal ID |
| **Seedance 2.6 / Flash** | 4–30 秒旗舰多模态对白（`doubao-seedance-2-6-261215`）与快速预演/空镜（`doubao-seedance-2-6-flash-261215`） | 每条参考只担单一职责（30 图/10 影/10 音）；帧模式填 `adaptive`；抑制随机配乐 |
| **MAGI-2 / MAGI-2.5** | 4–30 秒原生 1080p 25fps 多镜切镜（`[0-4s] ...`）；MAGI-2.5 扩展至 70 参考与 `video_edit`/`video_extend` | MAGI-2 限制综合参考 20 条（44.1kHz 立体声）；与 24fps 混剪前统一帧率 |
| **Meta Muse Video 2** | 高性价比 4–30 秒对白表演（`meta/muse-video-2`）、引号+时间码台词导演、20 图参考与 `continue-video` | **原生仅 720p 24fps**（1080p/4K 需外部超分）；`$0.08/s` 可配置参考档位 |
| **Veo 3.1 / Vidu Q3** | Veo 3.1（`google/veo-3.1`）电影质感主镜与首尾帧；Vidu Q3（`vidu/vidu-q3`）1–16 秒多图角色锁（中英日三语） | Veo 3.1 严格校验 **4 / 6 / 8 秒**离散时长；Vidu Q3 超 16 秒须按出口态拆镜 |
| **Wan 3.0 / Kling 4.5 / MiniMax H3** | Wan 3.0（`wan3.0-video`）5–30 秒 R2V 长段；Kling 4.5 10–45 秒长动作；MiniMax H3 2–15 秒冲击插镜 | Wan R2V 与首尾帧互斥（30 秒视频总预算）；H3 标准 4 秒起生 |
| **LTX-2.5 Fast / Pro** | Fast：**2–20s**、最高 **1440p** 原生多镜切镜 + 音画同步 + Audio-to-Video（`a2v`）；Pro：**2–10s**、720p/1080p **DFR 精细人脸与短文字**（`fal-ai/ltx-2.5/text-to-video/fast|pro`） | `open-weights-community`（Lightricks 社区许可）；商用广告/出海短剧请在 `budget_router.py` 启用 `--commercial-safe-only` 零版权盲区路由 |
| **LTX-2（开源音画 DiT）** | 本地/低成本单 pass 4K 50fps 开源 DiT（`fal-ai/ltx-2/text-to-video/fast`，ComfyUI 友好） | `open-weights-community`；本地默认 `$0.00/s`（云端可通过 `--rates` 覆盖）；放量前先做单镜显存与口型实测 |
| **已退役拦截：OpenAI Sora** | `sora` / `sora-2` / `sora-2-pro`（OpenAI Sora API 已于 2026-09-24 停服） | 分镜校验与预算路由自动报错拦截，推荐替代路线（`seedance-2.6` / `muse-video-2` / `magi-2` / `magi-2.5` / `veo-3.1`） |

无密钥示例模型卡：[`model-card.wan3.example.yaml`](skills/dramake/assets/templates/model-card.wan3.example.yaml) · [`model-card.seedance25.example.yaml`](skills/dramake/assets/templates/model-card.seedance25.example.yaml)。

<a id="ecosystem"></a>

## 生态协同飞轮与三仓 MCP 矩阵

Dramake 补齐了 **Open AI Video Suite** 三仓 MCP 闭环，通过统一 **`shot-manifest.json` v1.0** 契约（标准 `tracks[]` `{id, kind, label}`、纯视觉 `shots[]` + `media_kind`、独立 `audio_events[]` 及 `extensions.dramake`）无缝联动——详见 [`mcp/README.md`](mcp/README.md) 与 [`mcp-bridges.md`](skills/dramake/references/mcp-bridges.md)：

| 生态仓库 | MCP 服务 | 启动命令 | 承担环节 |
|---|---|---|---|
| **Dramake**（本仓库） | **[`dramake-mcp`](mcp/README.md)**（[`server.json`](mcp/server.json)） | `python3 mcp/dramake_mcp.py` | 零依赖 9 工具本地服务：脚手架、13 表/`--delivery` 质检、离线动态分镜、多模型分层预算路由、粗剪/手机框/剪映/EDL 与 `shot-manifest.json` v1.0 |
| **[ClipForge](https://github.com/xixihhhh/clipforge)** | `clipforge-mcp v0.3.2` | `npx -y --package https://github.com/xixihhhh/clipforge/releases/download/v0.13.2/clipforge-mcp-0.3.2.tgz clipforge-mcp` | 零密钥素材/配音快剪、商品原图保真带货剧情与 N×M A/B 变体矩阵 |
| **[HotClip](https://github.com/xixihhhh/hotclip)** | `hotclip-mcp v0.39.0` | `npx -y https://github.com/xixihhhh/hotclip/releases/download/v0.39.0/hotclip-mcp-0.39.0.tgz` | 本地 ASR 转写、成片高光切片、9:16 竖屏重排与可编辑双语 SRT 导出 |

同时无缝配合 **`ffmpeg-skill` 与主流剪辑软件** —— 直接将 `shot-manifest.json`、CMX 3600 `edit.edl`、`jianying/` 剪映草稿交给 FFmpeg（`-16 LUFS` 响度、J/L cut 混音）、剪映、OpenCut 或 DaVinci Resolve。

**配套开源工程工具（原生兼容 `shot-manifest.json` v1.0）：**
- **[MuxGate](https://github.com/xixihhhh/muxgate)**（[官网](https://xixihhhh.github.io/muxgate/)）—— 单二进制 Go 异步媒体网关：为 Seedance / 可灵 Kling / 万相 Wan / Veo 提供**零重复计费 SHA-256 缓存**、**资产自动镜像金库**、`shot-manifest.json` 并发批渲染与**美元预算硬熔断**（`brew install xixihhhh/tap/muxgate`）。
- **[CutBridge](https://github.com/xixihhhh/cutbridge)**（[官网](https://xixihhhh.github.io/cutbridge/)）—— 剪辑工程转换与降级标注，支持 **`shot-manifest.json` ↔ DaVinci Resolve（FCPXML v1.10）/ Premiere Pro / 剪映与 CapCut / OTIO**，附带时间轴可视化 `git diff` 与 8 条交付前预审（[安装方式](https://github.com/xixihhhh/cutbridge#readme)）。

<a id="examples"></a>

## 6 大可运行生产示例包

全部 **6 大生产示例包**（外加 [30 秒离线体验包](examples/quick-try/README.md)）均带有通过 CI 与 `validate_plan.py` 全量校验的生产清单，克隆后即可离线运行。其中示例 1–2 随包提供本地实媒用于 `--delivery` 与导出质检，示例 3–6 提供贴合剧情的完整多段 CSV 清单（`block-manifest.csv`、`shot-plan.csv`、`edit-timeline.csv`），绝不把未验收的生成视频冒充为成片：

| # | 生产示例包 | 规格与随包清单 | 克隆后可立即运行的离线命令 |
|---|---|---|---|
| **1** | **[《末班信》（*The Last Letter*）](examples/last-letter/README.md)** | 8 秒 9:16 随包样片、分镜图、中英 SRT、`scenes.csv` 与 `--delivery` 清单 | `python3 scripts/check_export.py examples/last-letter/media/last-letter.mp4 --layout portrait --require-audio --srt skills/dramake/assets/examples/last-letter/last-letter.zh.srt --scene-list skills/dramake/assets/examples/last-letter/scenes.csv --edit-timeline skills/dramake/assets/examples/last-letter/edit-timeline.csv` |
| **2** | **[剪辑交接包](examples/edit-handoff/README.md)** | 36 秒本地实媒、1.25x 变速 + `dissolve:0.5`、`output_sha256` 与 12 帧接触表 | `python3 scripts/validate_plan.py --delivery --timeline skills/dramake/assets/examples/edit-handoff/edit-timeline.csv --jobs skills/dramake/assets/examples/edit-handoff/generation-jobs.csv --candidates skills/dramake/assets/examples/edit-handoff/candidate-scorecard.csv` |
| **3** | **[90 秒真人家庭短剧](examples/live-action-90s/README.md)** | 《没人认领的晚餐》：4 长段、14 镜头、无缝 90s 时间线与 `cost-plan.csv` | `python3 scripts/validate_plan.py --block-manifest examples/live-action-90s/block-manifest.csv --shot-plan examples/live-action-90s/shot-plan.csv --timeline examples/live-action-90s/edit-timeline.csv --cost examples/live-action-90s/cost-plan.csv` |
| **4** | **[90 秒宠物独立短片](examples/standalone-90s/README.md)** | 《猫咪偷回太阳》：3 长段、12 镜头，含完整 6 字段物理向量与静音笑点合同 | `python3 scripts/validate_plan.py --block-manifest examples/standalone-90s/block-manifest.csv --shot-plan examples/standalone-90s/shot-plan.csv --timeline examples/standalone-90s/edit-timeline.csv` |
| **5** | **[单元剧](examples/anthology-episode/README.md)** | 《夜班失物招领》：4 长段、15 镜头、后期文字板（`TP_TICKET_01`）与多人声线锁 | `python3 scripts/validate_plan.py --block-manifest examples/anthology-episode/block-manifest.csv --shot-plan examples/anthology-episode/shot-plan.csv --timeline examples/anthology-episode/edit-timeline.csv` |
| **6** | **[连续短剧](examples/serialized-episode/README.md)** | 《打烊前十分钟》：4 长段、14 镜头与跨集 `story-memory.csv` 人物知识表 | `python3 scripts/validate_plan.py --block-manifest examples/serialized-episode/block-manifest.csv --shot-plan examples/serialized-episode/shot-plan.csv --timeline examples/serialized-episode/edit-timeline.csv --story-memory examples/serialized-episode/story-memory.csv` |

<a id="docs"></a>

## 文档索引、评测与本地校验

| 入口 | 用途 |
|---|---|
| [中文主 Skill](skills/dramake/SKILL.md) · [English Skill](skills/dramake/SKILL.en.md) | 完整工作流、十条铁律与触发说明 |
| [评测与确定性验证说明](docs/evaluation.zh-CN.md) · [English Evaluation](docs/evaluation.md) | 8 类 100% 离线拦截翻车场景、35 项结构化用例（138 条检查点）与零虚构分数原则 |
| [`dramake-mcp` 服务说明](mcp/README.md) · [`mcp/server.json`](mcp/server.json) | 零依赖 Python 3 stdio MCP 服务与多客户端接入配置 |
| [导演、镜头与节奏](skills/dramake/references/directing-camera-and-pacing.md) | 导演意图、运镜合同、内部切镜与节奏曲线 |
| [喜剧可读性与动画化表演](skills/dramake/references/comedy-and-animated-performance.md) | 宏观反转、静音笑点合同、反应停顿与混合拟人表演 |
| [角色、声线与道具锁](skills/dramake/references/identity-voice-and-reference-locks.md) · [重复道具圣经](skills/dramake/assets/templates/prop-bible.md) | 人物、服装、重复道具、后期文字图层与参考权威 |
| [空间地图与走位](skills/dramake/references/spatial-blocking-and-world-state.md) · [系列记忆](skills/dramake/references/series-memory-and-source-adaptation.md) | 地点锚点、镜面/巨物尺度、长篇切片与人物知识 |
| [模型路由](skills/dramake/references/model-router.md) · [费用授权](skills/dramake/references/authorization-and-batch.md) | 运行时 schema 解析、可替换模型卡、预算上限与停止条件 |
| [物理与失败模式](skills/dramake/references/physics-and-failure-modes.md) · [QA 修复](skills/dramake/references/qa-and-repair.md) | 接触物理、运动向量、候选盲评与最小修复 |
| [任务恢复与候选谱系](skills/dramake/references/production-operations-and-recovery.md) · [剪辑与发布](skills/dramake/references/editing-delivery-and-release.md) | 幂等键、超时找回、可编辑交付与导出预检 |
| [MCP 桥接与 `shot-manifest.json`](skills/dramake/references/mcp-bridges.md) | `dramake-mcp`、`clipforge-mcp`、`hotclip-mcp`、`ffmpeg-skill` 配置与 v1.0 契约 |
| [匿名实测记录](benchmarks/tested-observations.md) · [验证报告](evals/benchmark-report.md) | 带日期实测观察、35 项评估用例与证据边界 |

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

python3 evals/check_evals.py
python3 -m unittest discover -s tests -v
python3 scripts/check_bilingual.py
python3 scripts/package_skill.py --verify
```

</details>

## Star 趋势

<a href="https://www.star-history.com/#xixihhhh/ai-short-drama-skill&amp;Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=xixihhhh/ai-short-drama-skill&amp;type=Date&amp;theme=dark" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=xixihhhh/ai-short-drama-skill&amp;type=Date" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=xixihhhh/ai-short-drama-skill&amp;type=Date" width="100%" />
 </picture>
</a>

## 安装、贡献、安全与许可

- **在线演示官网**：[xixihhhh.github.io/ai-short-drama-skill/zh.html](https://xixihhhh.github.io/ai-short-drama-skill/zh.html)（[English](https://xixihhhh.github.io/ai-short-drama-skill/) · [`llms.txt`](docs/llms.txt)）
- **安装包与指南**：[`dist/dramake.skill`](dist/dramake.skill?raw=true) · [Releases](https://github.com/xixihhhh/ai-short-drama-skill/releases) · [Agent 安装手册](install.md)
- **社区与治理**：[贡献指南](CONTRIBUTING.md) · [行为准则](CODE_OF_CONDUCT.md) · [安全策略](SECURITY.md) · [隐私与数据流向](PRIVACY.md) · [Issues](https://github.com/xixihhhh/ai-short-drama-skill/issues)
- **元信息**：[更新日志](CHANGELOG.md) · [引用信息](CITATION.cff) · 许可证：[MIT](LICENSE)

<div align="center">

**从文字开始。用证据验收。把片段变成作品。**

</div>
