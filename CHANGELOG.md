# 更新日志

[English](CHANGELOG.en.md)

## 1.7.2 - 2027-01-02

- **首屏真实交互工作台与实跑动态分镜动图预览**：新增 `1440×900` 实拍交互式动态分镜与 14 模型路由工作台截图 `docs/assets/hero-studio.png`，以及由 `scripts/animatic_builder.py` 实跑生成的 6 镜 16:9 暗色离线故事板动图 `docs/assets/animatic-preview.gif`（含实时运镜向量、`dialogues.v1.json` 同步字幕与连续性校验），并直接嵌入 `README.md` 与 `README.zh-CN.md` 首屏。
- **全量版本与离线安装包同步**：同步 `1.7.2` 至全部 12 个 Skill、`mcp/dramake_mcp.py`（9 工具全量 4 项布尔 `annotations`）、全客户端插件清单（保留 512×512 `.claude-plugin/icon.png`）、5 语 README 与双语官网，全通 `unittest`、`check_bilingual.py`、`claude plugin validate --strict --profile directory .` 与 9 视口无头 Chrome 核验，重打包 `< 300 KB` 的 `dist/dramake.skill`。

## 1.7.1 - 2027-01-02

- **官方目录就绪：MCP 全量标准 `annotations` 与 512×512 PNG 品牌图标**：为 `dramake-mcp` 全部 9 个离线工具补齐完整标准 MCP `annotations`（唯一 `title` + `readOnlyHint` / `destructiveHint` / `idempotentHint` / `openWorldHint`），并在 `tests/test_mcp_server.py` 与 `tests/mcp_sdk_smoke.py` 新增 100% 强制断言；新增极简几何 512×512 PNG 图标 `.claude-plugin/icon.png` 并同步声明到 `plugin.json`、`.claude-plugin/plugin.json`、`.codex-plugin/plugin.json`、`.cursor-plugin/plugin.json` 及市场清单，实跑 `claude plugin validate --strict .` 零警告通过且消除 `ICON_MISSING`。
- **首屏零上传在线试玩与统一制片生态互导**：在 `README.md` / `README.zh-CN.md` 首屏下方新增精炼互导卡片，直连 CutStudio、BeatDeck、CutBridge Inspector、MCPTape SkillGate、ClipForge 交互画廊与 HotClip 审片挑战；重打包 `< 300 KB` 的 `dist/dramake.skill` 并全通官方 Python MCP SDK `1.30.0` & `2.4.1`。

## 1.7.0 - 2027-01-02

- **新增 Lightricks `LTX-2.5`（`ltx-2.5-fast` / `ltx-2.5-pro`）与 14 套活跃分镜预设（`as_of: "2027-01-02"`）**：在 `storyboard-profiles.json` 与 `model_shots.py` 接入 **`ltx-2.5-fast`**（2–20s、最高 **1440p**、原生多镜头切镜 `[0-5s] ...` + 音画同步 + Audio-to-Video `a2v` 驱动、`license_tier: "open-weights-community"`）与 **`ltx-2.5-pro`**（2–10s、720p/1080p、**DFR 精细人脸与短文字保真**、`license_tier: "open-weights-community"`），同时新增 `1440p` 分辨率校验与 `source_audio` 音频驱动校验，活跃模型总数扩展至 **14 套**。
- **全量商用许可等级（`license_tier`）与 `--commercial-safe-only` 商用安全路由（`budget_router.py` + `dramake-mcp`）**：为全部 14 套预设补齐 `license_tier`（`commercial-api` / `open-weights-apache2` / `open-weights-community`）与 `provenance_disclosure` 商用合规提示；在 `budget_router.py` 与 MCP 工具 `optimize_episode_budget` 新增 **`--commercial-safe-only` / `commercial_safe_only`** 开关（仅路由 `commercial-api` 或 `open-weights-apache2` 模型并过滤非商用安全备选，面向商用广告/出海短剧零版权盲区），所有内置费率继续标注为用户可配置参考单价（支持 `--rates` 覆盖），并在导出的 **ClipForge / MuxGate / NodeReel** 生产包中全量透传 `license_tier` 与 `provenance_disclosure` 元数据。
- **评测、互动页、清单与打包全量同步**：新增 `eval #36`（总计 36 条结构化评测），升级 `docs/animatic-lab.html`、中英官网、双语 `model-storyboards.md` / `model-router.md`、6 份 `README*.md`、全客户端插件清单与 `< 300 KB` 的 `dist/dramake.skill`，并全通官方 Python MCP SDK `1.30.0` & `2.4.1` 双代冒烟与真 Chrome 核验。

## 1.6.1 - 2026-12-31

- **新增阿里旗舰 HappyWan（通义万相 × HappyHorse，又称 Wan 4.0）与 12 套活跃预设**：在 `storyboard-profiles.json`（扩展至 12 套活跃预设）与 `model_shots.py` 接入 **`happywan`**（并支持 `happywan-prime` 加速档别名）：`duration_s: [2, 45]`（单次最高 **45 秒**连续长镜，比 Wan 3.0 长 50%，极适合短剧长对白一镜到底）、`480p / 720p / 1080p` @ 24fps、7 种画幅（`16:9`/`9:16`/`1:1`/`21:9`/`4:3`/`3:4`/`adaptive`）、原生 30+ 语种与方言对白 + BGM + 音效、`reference_max: {"image": 50, "video": 10, "audio": 10}`（共 70 参考）、支持 `t2v`/`first_frame`/`first_last_frame`/`r2v`/`video_edit`/`video_extend` 及 25,000 字符提示词上限。
- **分层预算路由器接入 >30s–45s 一镜到底免拆镜路由与跨平台官方 ID 对齐（`budget_router.py`）**：接入 `happywan` 与可选 `happywan-prime`（全部单价继续显式标明为用户可配置参考费率并支持 `--rates` 覆盖）；在 `quality` 与 `balanced` 策略下自动将 31–45s 长对白/叙事一镜到底路由至 `happywan` 免拆镜，>45s 精确等和拆镜；下游生产包导出精确平台 ID：ClipForge / DashScope / MuxGate 使用 `happywan`，OpenRouter / NodeReel 使用 `alibaba/happywan`，并附带 `provider_routes` 映射 `fal: alibaba/happy-wan/text-to-video`。
- **文档、互动页与全清单同步**：扩展 `skills/dramake-wan3/SKILL.md` 全面对照 HappyWan（Wan 4.0）与 Wan 3.0 差异，同步双语 `model-router.md` / `model-storyboards.md`、6 份 `README*.md`、`docs/animatic-lab.html`（支持最高 45 秒单镜编辑与 HappyWan 选择）、中英官网、35 条结构化评测集、全客户端插件清单与 `< 300 KB` 的 `dist/dramake.skill`，并全通官方 MCP SDK `1.30.0` & `2.4.1` 双代冒烟与真 Chrome 1440/390 验收。

## 1.6.0 - 2026-12-31

- **2026 年底最新 11 套视频模型分镜与退役模型拦截（`storyboard-profiles.json` + `model_shots.py`）**：将目录 `as_of` 更新为 `2026-12-31` 并为全部活跃预设补齐 `lifecycle: "active"` 与官方 Model ID；在已有 Seedance 2.6 / Flash、Wan 3.0、Kling 4.5、MiniMax H3 基础上全面接入 **MAGI-2**（482B MoE，4–30s，1080p 25fps，44.1kHz 立体声，最多 20 综合参考，支持 `[0-4s] ... [4-10s] ...` 时间区间切镜）、**MAGI-2.5**（托管旗舰，1080p 25fps 单 pass 音画，50 图/10 影/10 音共 70 参考，支持 `video_edit`/`video_extend` 与时间区间切镜）、**Meta Muse Video 2**（4–30s，原生仅 720p 24fps 并对 1080p/4K 触发 `upscale_required` 提醒，6 种画幅，引号+时间码台词导演与音色参考，最多 20 参考图，支持 `continue-video`）、**Veo 3.1**（严格 4/6/8s 离散时长与离散拆镜）、**Vidu Q3**（1–16s，多图角色锁，中英日三语原生音画）与 **LTX-2**（本地/低成本 4K 50fps 开源单 pass 音画 DiT，ComfyUI 友好）。同步新增 `deprecated_models` 拦截，对已于 2026-09-24 停服的 `sora` / `sora-2` / `sora-2-pro` 直接报错并推荐替代路线。
- **分层预算路由器升级与官方 Model ID 对齐（`budget_router.py`）**：接入全部 6 款新模型（所有内置单价继续显式标明为用户可配置参考费率并支持 `--rates` 覆盖）；升级三档策略：`quality` 面向主角/长镜/多参考优先路由 `seedance-2.6` / `magi-2` / `magi-2.5` / `kling-4.5` / `veo-3.1`；`balanced` 将常规对白表演路由至高性价比 `muse-video-2`（`$0.08/s` 参考价）、大场面走 `seedance-2.6` / `magi-2`、过渡空镜走 `seedance-2.6-flash` / `wan-3.0`；`economy` 优先 `muse-video-2` + `ltx-2`（本地开源 `$0.00/s` 参考价）+ 本地静态素材。导出 **ClipForge / MuxGate / NodeReel** 生产包 JSON 统一使用对齐官方 Model ID（`doubao-seedance-2-6-261215`、`meta/muse-video-2`、`sand-ai/magi-2/text-to-video`、`sand-ai/magi-2.5/text-to-video`、`wan3.0-video`、`fal-ai/ltx-2/text-to-video/fast` 等），并拦截退役 Sora 模型。
- **新增独立子技能与互动页升级**：新增自包含模块化子技能 `dramake-magi2`（覆盖 MAGI-2 与 MAGI-2.5 差异）与 `dramake-muse2`（全套件扩展至 12 个 Skill），同步更新全部客户端插件清单、双语模型路由/分镜文档、34 条结构化评测集与 `docs/animatic-lab.html`（新增单镜 2026 目标模型选择与官方 Model ID 导出），重新构建 `< 300 KB` 的 `dist/dramake.skill` 并通过官方 MCP SDK `1.30.0` & `2.4.1` 双代冒烟。

## 1.5.0 - 2026-12-30

- 新增离线可播放动态分镜故事板生成器 `animatic_builder.py`、MCP 工具 `build_animatic_preview` 与双语线上页 [动态分镜实验室](https://xixihhhh.github.io/ai-short-drama-skill/animatic-lab.html?lang=zh)：零外链确定性生成单文件 HTML5 互动故事板，内置结构化 SVG 构图框与推/拉/摇/移/跟/甩镜箭头、景别焦段与角色徽章、实时同步对白字幕条，以及前 3 秒钩子（Hook-3s）、集尾卡点悬念（Cliffhanger）、时长折线热力图、角色出场占比与连续性校验诊断面板。
- 新增多模型分层路由预算与拆镜优化器 `budget_router.py` 及 MCP 工具 `optimize_episode_budget`：面向 10–80 镜整集短剧，按镜头类型在 Seedance 2.6 / Seedance 2.6 Flash / Wan 3.0 / Kling 4.5 / MiniMax H3 / 本地静态素材间分层路由（`--strategy quality|balanced|economy`），内置费率显式标明为用户可配置参考单价并支持 `--rates <custom-rates.json>` 覆盖；自动拆分超长镜头为精确等和子镜头，输出透明成本对比及可直接导入 ClipForge / MuxGate / NodeReel 的结构化生产包 JSON。
- `dramake-mcp` 升级为 9 个零外部依赖离线工具，并同步通过官方 Python MCP SDK `1.30.0` 与 `2.4.1` 双代冒烟校验。

## 1.4.0 - 2026-12-30

- 新增 Seedance 2.6 和 Flash、Wan 3.0、Kling 4.5、MiniMax H3 的分镜提示词模板，离线检查时长、画幅、首尾帧、参考素材和原生音画。
- CLI 与 MCP 产出逐字段的 `continuity_patch` 和单镜修复指令，审阅后在副本上应用并复验。新增 MCP 工具只在内存里处理副本。
- [两集互动页](https://xixihhhh.github.io/ai-short-drama-skill/continuity-lab.html?lang=zh)支持六种穿帮，可复制修复指令、下载补丁或直接应用复验。

## 1.3.0 - 2026-12-27

- 跨集核对剧本和分镜，输出 JSON 与 Markdown 报告，定位服装、伤痕、道具状态与归属、说话人和时间线冲突。
- 镜头清单附带 `dialogues.v1.json`，保留跨镜原句、台词 ID 和按变速换算的素材区间。剧本 ID 与 SRT 映射可跨语言沿用。
- 两集样例支持本地命令和 MCP。结构化评测集扩展到 32 个场景、127 项检查点。

## 1.2.0 - 2026-12-26

- **零外部依赖 6 工具 `dramake-mcp` 与端到端单测**：新增纯 Python 3 标准库 stdio JSON-RPC 2.0 本地 MCP 服务 `mcp/dramake_mcp.py`（支持 NDJSON 与 `Content-Length` 双帧协议）、标准清单 `mcp/server.json` 与说明文档 `mcp/README.md`，直接代理 `init_project`、`validate_plan`、`estimate_cost`、`render_roughcut`、`check_export`、`reference_frames` 全部 6 个确定性离线工具，同步注册到 `plugin.json`、`.claude-plugin/plugin.json`、`.clawhub/manifest.json`，并配套端到端单测 `tests/test_mcp_server.py`，补齐 Open AI Video Suite 三仓 MCP 闭环。
- **结构化 `evals/` v2.0 与双语诚实评测文档**：将 `evals/evals.json` 升级至 v2.0 结构化规范（30 个场景、8 大制片分类、119 项客观可判检查点、66 项确定性检查映射、36 个已校验仓内文件引用），新增 `evals/check_evals.py` 校验器、`tests/test_evals_schema.py` 单元测试及双语诚实评测说明 `docs/evaluation.md` / `docs/evaluation.zh-CN.md`（清晰区分可离线复现的 8 类确定性拦截与必须人工审片的成片质量边界）。
- **6 大可运行生产示例包全部补齐真实 CSV**：为 `standalone-90s`、`live-action-90s`、`anthology-episode`、`serialized-episode` 4 套示例补齐贴合剧情的多段真实生产清单（`block-manifest.csv`、`shot-plan.csv`、`edit-timeline.csv`，按需配套 `cost-plan.csv` / `story-memory.csv`），与 `last-letter`、`lowfps-demo` 共同组成 6 大可离线验证的生产包，并由 `tests/test_examples.py` 纳入 CI 持续守护。
- **导演监控台社交分享卡、5 语 README 与 `security.yml` 扫描**：新增 1280×640 导演监控台分享卡 `docs/assets/social-preview.png` 并接入官网 `og:image`/`twitter:image`；新增日语 `README.ja.md`、韩语 `README.ko.md`、西班牙语 `README.es.md` 与全站 5 语切换栏（由 `check_bilingual.py` 校验标题结构与版本同步）；新增 `.github/workflows/security.yml`（Python AST 不安全调用/`shell=True` 检查、密钥正则扫描、Workflow 权限与不可信表达式加固及 Bandit 静态扫描）。
- **同步升级 Open AI Video Suite 兄弟仓 MCP 零克隆压缩包**：同步升级为 `clipforge-mcp v0.3.2`（`v0.13.2/clipforge-mcp-0.3.2.tgz`）与 `hotclip-mcp v0.39.0`（`v0.39.0/hotclip-mcp-0.39.0.tgz`），覆盖全部 5 语 README、`install.md`、`mcp/README.md`、`mcp-bridges.md`、`dramake-delivery-qa` 及 GitHub Pages 双语官网。

## 1.1.0 - 2026-12-25

- **离线粗剪与手机框审片页升级**：`render_roughcut.py` 新增 `--timeline` 别名与一键 `--out-dir` 打包输出，单条命令即可产出 `roughcut.mp4`、零 CDN 9:16 离线手机框审片页 `storyboard.html`（内置抖音 / TikTok / Reels / Shorts 安全区遮罩、实时同步字幕与「一键复制修改指令给 Agent」）、CMX 3600 `edit.edl`、`jianying/` 剪映草稿与跨仓统一 `shot-manifest.json`（`schema_version: "1.0"`）。
- **跨仓 `shot-manifest.json` v1.0 契约与 MCP 桥接同步**：严格分离纯视觉 `shots[]`（带 `media_kind`）、标准化 `tracks[]`（`{id, kind, label}`）、独立 `audio_events[]` 与 `extensions.dramake`，并同步升级零克隆 MCP 压缩包至 `clipforge-mcp v0.3.1`（`v0.13.1/clipforge-mcp-0.3.1.tgz`）与 `hotclip-mcp v0.38.1`（`v0.38.1/hotclip-mcp-0.38.1.tgz`）。
- **9 个子 Skill 独立自包含与 CLI 封装完善**：移除全部 9 个模块化子 Skill 中的 `../` 相对断链以支持任意单技能独立安装，补充顶层可执行脚本 `scripts/check_export.py` 与 `scripts/reference_frames.py`（`0755`），并新增子 Skill 隔离测试 `tests/test_subskills_standalone.py` 与 README 离线命令端到端测试 `tests/test_readme_cli.py`。
- **多端 Agent 插件清单与安装手册**：新增根目录 `plugin.json`、`.claude-plugin/plugin.json`、`.agents/plugins/marketplace.json`、`.codex-plugin/plugin.json`、`skills/dramake/agents/openai.yaml`、`.cursor-plugin/plugin.json`、`.cursor-plugin/marketplace.json`、`skills.sh.json`、品牌图标（`docs/brand/icon.svg` / `icon-512.png`）、Agent 安装手册 `install.md` 与清单校验测试 `tests/test_plugins.py`。
- **30 秒离线体验包、双语官网与社区治理**：新增零 API 体验包 `examples/quick-try/`，升级双语 README 首屏封面与《末班信》动图预览，发布中英文 GitHub Pages 官网（`docs/index.html`、`docs/zh.html`、`docs/llms.txt`、`docs/sitemap.xml`），补充 `SECURITY.md`、`PRIVACY.md`、`CODE_OF_CONDUCT.md`、YAML Issue Forms 及 Dependabot，并将 GitHub Actions CI 升级至 `actions/checkout@v7` 与 `actions/setup-python@v7`。

## 1.0.0 - 2026-12-07

- 仓库主文档升级为英文优先 `README.md`，同步维护完整简体中文 `README.zh-CN.md`（并保留 `README.en.md` 兼容镜像），新增 GitHub Actions CI 自动验证全部单元测试、双语同步、13 套模板校验与安装包完整性校验。
- 新增 9 个轻量可组合模块化子 Skill（`dramake-en`、`dramake-novel-adapt`、`dramake-character-bible`、`dramake-storyboard`、`dramake-seedance25`、`dramake-wan3`、`dramake-minimax-h3`、`dramake-anti-slop-review`、`dramake-delivery-qa`），保留完整 `dramake` 主 Skill，并新增 `.claude-plugin/marketplace.json` 与 `.clawhub/manifest.json` 生态分发清单。
- 新增 v1.0.0 本地生产与交付工具链：`init_project.py` 一键脚手架（含 `--clean-deliverable` 交付/QA 目录隔离与 `--clean-script` 内部自检表剥离）、`render_roughcut.py` 本地粗剪预览 / HTML 分镜板 / CMX 3600 EDL / 剪映草稿 / `shot-manifest.json` 导出、`estimate_cost.py` 费用核算，以及 `package_skill.py --verify` 打包校验。
- 新增 `mcp-bridges.md` / `en/mcp-bridges.md`（连接 `clipforge-mcp`、`hotclip-mcp`、`ffmpeg-skill` 与统一 `shot-manifest.json` v1.0 契约）及两份无密钥示例模型卡（`model-card.seedance25.example.yaml`、`model-card.wan3.example.yaml`）。
- 评估用例由 20 条扩展至 30 条，新增双语验证报告 `evals/benchmark-report.en.md`，并补充 2026-12 的 Kling 3 Omni、LTX-2.5 自托管状态、KittenTTS 2 Mini 与 Seedance 2.5 / Wan 3.0 Prime 观察记录。

## 0.9.0 - 2026-11-30

成片检查可用 PySceneDetect 场景表对照主视频轨的剪辑点，报告漏剪和额外切点。《末班信》示例包含 8 秒竖屏样片、原始分镜图、中英文 SRT 和剪辑交接表。

## 0.8.0 - 2026-11-20

实媒交付校验关联已验收源区间，核对速度、轨道空洞及成对转场。参考图按全片分页并带逐格时间码，尾帧按最终解码帧提取。安装包包含校验器和 36 秒低帧率示例。

## 0.7.0 - 2026-11-20

- 安装包新增离线成片检查命令，可校验显示画幅、音轨及配套 SRT 字幕时间。
- 补充实测的本地法德配音路线、LTX-2.5 对白试拍方案，并修正中英文安装包链接。

## 0.6.0 - 2026-08-30

- 新增地点锚点、角色走位、镜面拓扑、巨物尺度和异常空间反向检查，减少瞬移、错误出口、复制物与尺度漂移。
- 新增长篇/系列事实、人物知识、时间线、揭示状态、来源切片和恢复游标，支持跨集连续性与大文本改编。
- 新增请求指纹、幂等键、任务状态、取消/恢复、并发租约和候选谱系；未知任务必须先找回，阻止盲目重复付费。
- 新增 MUST-HIT 后候选盲评、单变量重试与独立评审角色，避免只凭“最好看”选择不可剪辑镜头。
- 新增正式剪辑时间线、可用区间、媒体标准化、分轨、可编辑交付和发布前技术门。
- 增加五个生产模板、五类机器校验与回归测试；Skill 正文继续不记录具体案例或同类项目名称。

## 0.5.1 - 2026-08-28

- 新增参考资产依赖图、角色/场景/道具设定图与分镜图生成方法。
- 明确多姿势拼版只锁身份、空景只锁空间、分镜图只锁单帧状态，避免职责冲突和角色复制。
- 增加从构图母帧到视频时间提示词的验收顺序与引用编译检查。
- 移除具体案例与开源项目来源记录，只保留可执行的通用生产规则。

## 0.5.0 - 2026-08-28

- 新增预演、覆盖方案与冻结关键帧门禁，避免视频模型首次决定身份、空间与关键构图。
- 新增按模式编译的导演提示词骨架、MUST-HIT 优先级、事件负载降级与请求指纹规则。
- 模型路由改为运行时解析精确 model ID/schema，并补充 Wan 3、Seedance 2.5、MiniMax H3、Kling 3 Omni 与静态图像路线的正式来源。
- 交付物改为按诊断、剧本、生产包、执行和发布逐级增加，不再为局部请求制造整套空表。
- 新增生成 DAG、请求确认失效/任务找回规则，以及跨镜头音乐弧和声音状态字段。

## 0.4.0 - 2026-08-26

- 新增喜剧可读性与动画化表演模块：60–120 秒内容先建立宏观因果链和有铺垫的主反转，再让每个局部笑点改变主线状态；
- 每个重点笑点强制记录正常状态、可见原因、观众信息优势、角色误判、反应停顿、揭晓和后果，视线或遮挡不成立即拒绝；
- 支持“写实环境/毛发材质 + 动画演员式拟人表演”，锁定表情姿势库、蓄力、过冲、回稳和受控变形，同时继续阻断穿模、瞬移、数量与内容漂移；
- 新增背景反应角色、事件负载预算和多人说话者/嘴型绑定，工作人员台词被猫咪开口等错误升级为 P0；
- 扩展角色、道具、生成段、镜头、音频和 QA 模板，并让校验器检查喜剧合同与活跃说话者字段。

## 0.3.3 - 2026-08-26

- 新增重复/跨场景/文字道具圣经：先用高保真图像路线固定多视角几何、尺度、材质与状态，并用 `prop_id/state_id/text_plate_id` 贯穿分镜、生成和验收；
- 精确文字与道具几何分层，默认使用同一透明 PNG/矢量图层后期跟踪合成，阻止印章、秤、包装等跨幕改字或变形；
- 将倒车、转向、脱落和碰撞编译成起点、控制输入、世界/屏幕向量、阶段序列和稳定终态；计划意图与实际像素方向不一致即拒绝；
- 新增冲击镜头结构与 Hero Insert 路由，让钩子/碰撞/高潮获得有动机的近镜头遮挡、尺度变化、机位反应、同步声音和可见后果；
- 扩展连续性、生成段、镜头和 QA 模板，校验器会拒绝缺少物理事件合同或冲击结构的计划。

## 0.3.2 - 2026-08-25

- 新增可选的抖音 60–120 秒高密度节奏预设：3 秒冲突、10 秒即时目标、90 秒 18–24 个有效节拍；
- 增加每 15–25 秒微任务闭环、约 30 秒配音场景多轮对话与 4–7 个可见动作/反应；
- 强制一个宏观目标贯穿全片、所有换场具备因果桥，并明确有效节拍不等于切镜或生成请求；
- 新增 Wan 3 参考驱动多角色原生对白路线：图/视频/声线一一绑定、完整长段表演、干净原生音轨、R2V/首尾帧互斥和输入视频时长预算；
- 将预设写入中英文 Skill、故事/导演参考和生产简报，并新增评估场景与自动化回归测试。

## 0.3.1 - 2026-08-25

- 重做 GitHub README 首屏、快速开始、工作流、模型路由、验证与文档导航；
- 新增“与同类方案的区别”以及 Story Doctor、Visual Director、Continuity Keeper 等八类内置能力说明；
- 增加 Codex、Claude Code、WorkBuddy 和 Agent Skills 兼容关键词，并明确验证级别与安装边界；
- 保持中文默认与英文镜像同步。

## 0.3.0 - 2026-08-25

- 正式命名为 Dramake，定位为“小白也能从文字串起导演级短剧”的单一 Skill；
- 中文改为默认文档，并为 README、Skill、参考资料、模板、示例、实测记录、贡献指南和 Issue 模板提供同步英文镜像；
- 新增导演意图、价值翻转、镜头合同、运镜动机、内部切镜预算、节奏曲线与场景边界规则；
- 新增角色/服装/材质/声线/参考权威矩阵，阻止尾帧漂移、声线串角色与输出链无限传播；
- 增强原生对白、参考音频、外部配音、混合后期、J/L cut、环境底与人工 A/B 声线验收；
- 同时支持横屏与竖屏，要求分别构图、运镜、安全区和验收，不默认机械裁切；
- 新增镜头、声线、音频连续性模板及跨文件校验，拦截未验收父段、稀疏长段、越界镜头、未知声线和无授权付费计划；
- 扩展为 14 个场景评估用例，并明确评估覆盖不等于生成视频质量。

## 0.2.0 - 2026-08-25

- 从宠物视频扩展到真人、宠物、奇幻、动画、品牌、UGC、单元剧和连续剧；
- 分离生成段与剪辑节拍、模型能力与执行入口、质量档与付费授权；
- 增加项目状态、内容配置、声音边界和五种修复决定。

## 0.1.0 - 2026-08-25

- 首个服务商中立的 AI 短片/短剧 Skill；
- 支持独立短片、单元剧、连续剧、动态费用、连续性、物理和冷观众验收。
