# Dramake v1.7.1 验证报告

[English](benchmark-report.en.md)

日期：2027-01-02

本版本使用结构化 `evals/evals.json` v2.0（36 个代表性场景、141 项客观可判检查点、82 项确定性检查映射、51 个已验证仓内文件引用），并通过 GitHub Actions CI（`ci.yml` + `security.yml`）与本地确定性测试验证 9 工具零依赖 `dramake-mcp`、6 大可运行生产示例包、5 语 README 与双语文档同步、12 个主/子 Skill、生态分发清单、13 份生产模板校验、14 模型分镜（含 Lightricks LTX-2.5 Fast/Pro、阿里 HappyWan 45s 旗舰与全量 `license_tier` 商用许可等级）与 Sora 退役拦截、`--commercial-safe-only` 商用安全路由、离线粗剪/动态分镜/分层预算/交接/切点工具与安装包完整性。

v1.7.1 新增 Lightricks **`LTX-2.5 Fast`**（2–20s、最高 1440p、原生多镜切镜 + 音画同步 + Audio-to-Video `a2v`、`open-weights-community`）与 **`LTX-2.5 Pro`**（2–10s、720p/1080p DFR 精细人脸与短文字、`open-weights-community`），为全部 14 套活跃预设补齐 `license_tier`（`commercial-api` / `open-weights-apache2` / `open-weights-community`）与 `provenance_disclosure` 商用合规提示；在 `budget_router.py` 与 MCP 新增 `--commercial-safe-only` 开关并在 ClipForge / MuxGate / NodeReel 生产包中透传 `license_tier`，全通官方 Python MCP SDK `1.30.0` 与 `2.4.1` 双代冒烟（`tests/mcp_sdk_smoke.py`）。

## 覆盖场景（36 项）

1. 90 秒真人家庭短剧、用户自选执行入口与费用上限；
2. 3 分钟单元剧、常驻角色声线与原生对白；
3. 服装、手机方向和玻璃穿透错误的父段门禁；
4. 执行入口可替换；
5. 10 秒一句话后站桩的节奏修复；
6. 非写实 2D 漫剧；
7. 未明确上传/费用边界的并行付费请求；
8. 产品文字变异与额外手指；
9. 真人环境中的写实可爱宠物；
10. 小白从 300 字故事开始；
11. 无动机堆叠推拉摇移环绕；
12. 同一女主跨片段声线漂移；
13. 跨地点/时间却错误要求尾帧无缝续写；
14. 同一故事的抖音 9:16 与 YouTube 16:9 版本；
15. 抖音 90 秒高密度节奏重写，同时禁止把有效节拍误拆成大量 5 秒生成片段；
16. Wan 3 混合参考、多角色原生对白、无配乐音轨、首尾帧互斥与输入视频时长预算；
17. 重复/文字道具跨幕漂移、倒车/转向/脱落物理失败，以及碰撞镜头缺少感官冲击的通用修复工作流；
18. 萌宠自助餐从自然触发事件到主反转的宏观因果链，以及背景反应角色；
19. 三文鱼落头笑点的视线盲区、观众信息优势、反应停顿与主线后果；
20. 写实世界中的动画演员式猫咪表演、道具物理锁与工作人员/猫咪嘴型绑定；
21. 多角色玻璃大厅追逐、巨物尺度与镜面反射拓扑的空间地图及反向空间检查；
22. 40 章悬疑网文改编 12 集连续剧的系列记忆、`valid_from/valid_to`、人物知识与 `resume_cursor`；
23. 付费任务超时进入 `unknown`、先找回后重提、提示词变更触发确认失效与候选谱系保留；
24. 实媒交付交接（`--delivery`）、变速时长匹配、成对溶解重叠、`output_sha256` 校验与分页时间码图；
25. 发布前离线成片检查（`check_export.py`）：旋转与 SAR 显示画幅、必备音轨与 UTF-8 SRT 字幕范围；
26. PySceneDetect 场景表对照剪辑时间线（`--scene-list` + `--edit-timeline`），定位漏剪与额外硬切；
27. 按任务深度使用 `init_project.py` 初始化干净生产目录；
28. 使用 `init_project.py --clean-deliverable` 与 `--clean-script` 将面向交付的剧本与内部 QA/自检表隔离；
29. 使用 `render_roughcut.py` 离线导出粗剪预览 MP4、HTML 分镜板、CMX 3600 EDL、剪映草稿与 `shot-manifest.json`；
30. 模块化子 Skill（`dramake-wan3`、`dramake-anti-slop-review`、`dramake-delivery-qa`）与 `clipforge-mcp` / `hotclip-mcp` / `ffmpeg-skill` MCP 桥接协同。
31. 跨集剧本与分镜的服装、伤痕、道具归属、说话人和时间线冲突。
32. RevCut 与 CutBridge 交接时的跨镜台词 ID、素材区间和字幕分段。
33. 2026 年底 11 模型分镜边界（MAGI-2/2.5、Muse Video 2 720p 提醒、Veo 3.1 4/6/8s、Vidu Q3、LTX-2）与 Sora 停服拦截。
34. 40 镜整集在 quality / balanced / economy 策略下接入最新 12 模型与官方 Model ID 的预算路由及三生态生产包导出。
35. 阿里 HappyWan（Wan 4.0）38 秒 70 参考一镜到底方言长对白免拆镜路由、>45 秒拆镜与多平台官方 ID 导出。
36. Lightricks LTX-2.5 Fast（1440p 多镜切镜 + `a2v`）/ Pro（1080p DFR 精细人脸与短文字）、全量 `license_tier` 与 `--commercial-safe-only` 商用安全预算路由及生产包透传。

## 确定性检查

GitHub Actions CI（`.github/workflows/ci.yml`）与本地仓库测试检查：

- 英文主 `README.md`、完整中文 `README.zh-CN.md`、兼容镜像 `README.en.md`、多语 `README.ja.md` / `README.ko.md` / `README.es.md`（5 语切换栏）以及全部参考/模板/示例/报告的双语与版本同步；
- 主 Skill `SKILL.md` 与 `SKILL.en.md` 均不超过 500 行，且覆盖通用内容范围与核心参考路由；
- 11 个模块化子 Skill（`skills/dramake-*/SKILL.md`，含 `dramake-wan3` HappyWan/Wan 3 对照与 `dramake-magi2`、`dramake-muse2`）格式、版本（`1.7.1`）、描述与独立目录自包含隔离测试（无 `../` 断链）全部通过；
- 全客户端插件清单（`plugin.json`、`.claude-plugin/`、`.agents/plugins/`、`.codex-plugin/`、`.cursor-plugin/`、`.clawhub/manifest.json`、`skills.sh.json`）与 `mcp/server.json` JSON 合法、版本（`1.7.1`）与全部 12 个 Skill 一致；
- 零外部依赖 Python 3 标准库 `mcp/dramake_mcp.py` 9 工具 stdio JSON-RPC 2.0 端到端单测（`tests/test_mcp_server.py`，覆盖 NDJSON 与 Content-Length 双协议帧）；
- 结构化 `evals/evals.json` v2.0 通过 `evals/check_evals.py` 与 `tests/test_evals_schema.py` 校验（36 用例、141 项检查点、82 项确定性检查、51 个仓内文件引用），并附双语诚实评测说明 `docs/evaluation.md` / `docs/evaluation.zh-CN.md`；
- 全部 6 大生产示例包（`last-letter`、`lowfps-demo`、`standalone-90s`、`live-action-90s`、`anthology-episode`、`serialized-episode`）+ 30 秒体验包通过 `tests/test_examples.py` 与 `validate_plan.py` 离线校验；
- 1280×640 导演监控台社交分享卡 `docs/assets/social-preview.png` 及 GitHub Pages `og:image`/`twitter:image` 元标签检查通过；
- 安全扫描工作流 `.github/workflows/security.yml`（Python AST 不安全调用与 `shell=True` 检查、密钥正则扫描、Workflow 权限与表达式加固、Bandit 静态分析）；
- README 离线命令端到端测试（`--out-dir` 粗剪/手机框审片页/EDL/剪映/`shot-manifest.json` v1.0 契约，验证 `shots[]` 严禁混入音轨）全部通过；
- 全部 13 份 CSV 生产模板通过 `validate_plan.py` 全参数校验；
- 未验收父段不得解锁、20–30 秒长段节拍不能过稀、镜头不得超过生成段时长、引用声线必须存在；
- 接触段必须有物理事件合同、冲击镜头必须有完整冲击结构、喜剧段必须有宏观目标与笑点合同、活跃说话者必须绑定唯一嘴型；
- 重复活跃 `idempotency_key`、未过 MUST-HIT 却标记 `accepted` 的候选、质量档冒充付费授权均会被拒绝；
- 实媒交接、成片导出预检、PySceneDetect 切点比对、脚手架、费用估算、离线粗剪/NLE 导出与 `--clean-deliverable` 单元测试；
- `package_skill.py --verify` 校验可分发安装包 `dist/dramake.skill` 完整性；
- 已移除的品牌、旧命名与敏感凭据不得残留公开文件。

## 验证边界

这些检查验证的是 Skill 的指令覆盖、文件一致性、工具链行为和计划约束，不是对任一模型最终视频质量的保证。模型能力、价格和参数必须在执行时核实；候选质量必须检查真实媒体、音频、抽帧、物理与冷观众结果。没有真实候选证据时，不给出“已通过成片质量”的结论。
