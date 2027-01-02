# Dramake 评测与确定性验证说明

[English](evaluation.md)

Dramake **绝不编造虚构的大模型胜率分数、自评百分比或未经实测的“画质提升率”**。AI 视频模型的成片效果始终取决于用户选择的模型、当前执行入口参数，以及对真实生成画面与声音的直接核验。

Dramake 严格区分两类证据：**本地离线可 100% 复现的确定性门禁**，以及**必须由人类与冷观众在真实成片上核验的主观/像素质量**。

## 离线确定性门禁可 100% 拦截的 8 类短剧翻车场景

以下 8 类高频 AI 短剧翻车问题，全部在付费批量生成前或最终发布前由本地离线脚本直接拦截（零云端 API Key）：

| # | 真实短剧翻车场景 | 离线确定性门禁规则 | 拦截脚本 / MCP 工具 |
|---|---|---|---|
| **1** | **失败父段污染下游所有镜头**（服装/道具/物理穿帮仍被用作续写尾帧） | 拒绝 `continuity-ledger.csv` 中父段未标记 `accepted` 或缺少 `observed_exit_state` / `tail_frame` 的任何可执行子段 | `scripts/validate_plan.py` · `validate_plan` |
| **2** | **10–30 秒“站桩僵死”与滥拆 5 秒素材拼盘** | 拒绝 `>=20s` 长段少于 4 个节拍、`>=10s` 段少于 2 个节拍、`value_before == value_after` 无价值变化、或镜头超时越界 | `scripts/validate_plan.py` · `validate_plan` |
| **3** | **跨段声线漂移、无授权参考音与嘴型错配** | 跨表核验 `voice_id`、强制参考音频具显式授权 `rights_status`，并要求活跃说话人绑定 `visible_mouth_owner` 与非说话人闭嘴态 | `scripts/validate_plan.py` · `validate_plan` |
| **4** | **物理接触/运动方向失控与静音看不懂的笑点** | 强制接触段写全 `physical_event_contract`、接触镜头写全 6 项向量/阶段字段、冲击镜写 `impact_pattern`、喜剧镜写全 6 项笑点合同 | `scripts/validate_plan.py` · `validate_plan` |
| **5** | **超时重复扣费与画质档冒充消费授权** | 拒绝活跃态重复 `idempotency_key`（`submitted`/`processing`/`unknown`）、要求子候选注明 `changed_variable`、并校验 `cap_requests` 与独立 `authorization_mode` | `scripts/validate_plan.py` · `scripts/estimate_cost.py` |
| **6** | **质检后素材被悄悄替换或未过 MUST-HIT 却强行放行** | `--delivery` 实测本地文件 `output_sha256`、`accepted_range_id`、1 ms 精度变速/成对溶解与无缝主轨，同时拒绝 `must_hit_result == fail` 的 `accepted` 候选 | `scripts/validate_plan.py --delivery` · `validate_plan` |
| **7** | **竖屏成片带旋转元数据、缺音轨、字幕越界与切点滑移** | 综合 rotation + SAR 校验真实显示方向、拦截无音轨与超时 UTF-8 SRT，并用 PySceneDetect 场景表 1 对 1 比对 `edit-timeline.csv` 查漏剪/多剪 | `scripts/check_export.py` · `check_export` |
| **8** | **内部自检表混进交付剧本，或音轨污染 `shot-manifest.json`** | `--clean-deliverable` 与 `--clean-script` 自动剥离自检表到独立 `qa/`；`shot-manifest.json` v1.0 严格保证 `shots[]` 仅含视觉镜头、音轨归入 `audio_events[]` | `scripts/init_project.py` · `scripts/render_roughcut.py` |

## 结构化评测集覆盖矩阵（`evals/evals.json` v2.0）

`evals/evals.json` 共定义 **36** 个典型短剧场景，覆盖 **8** 大生产类别，包含 **141** 条可客观判定的 `expectations` 检查点（每条场景 3–5 项）、**82** 项映射的 `deterministic_checks` 以及 **51** 处经校验真实存在的仓库文件引用——全部由 `evals/check_evals.py` 在 GitHub Actions CI 中持续校验。

| 分类 | 用例数 | 客观检查点覆盖范围 |
|---|---:|---|
| `story-and-pacing` | 2 | 小白纯文本起步路由、抖音 90 秒 3 秒钩子 / 10 秒目标 / 18–24 有效节拍且禁止拆碎 5 秒片段 |
| `character-prop-voice-canon` | 4 | 声线圣经锁定、非写实 2D 漫剧风格锁、写实宠物行为锁、重复道具与后期文字板母版 |
| `directing-and-spatial` | 4 | 修复 10 秒站桩镜头、拒绝无动机运镜堆叠、9:16 与 16:9 独立构图、`spatial-plan.csv` 锚点/镜面/巨物尺度拓扑 |
| `model-routing-and-budget` | 8 | 服务商中立选路、Wan 3 R2V 互斥与 30 秒预算、14 模型分镜边界（HappyWan 45s/70 参考旗舰、MAGI-2 Apache-2.0/2.5、Muse Video 2 720p、Veo 3.1 4/6/8s、Vidu Q3、LTX-2.5 Fast 1440p A2V / Pro DFR / LTX-2）+ `license_tier` + Sora 退役拦截、`--commercial-safe-only` 商用安全分层路由与多平台官方 Model ID 导出 |
| `physics-and-anti-slop-qa` | 5 | 玻璃穿透/换装父段门禁、多指/变异标签分离、跨场景重锚、倒车/冲击向量合同、纯净交付剧本隔离 |
| `comedy-and-performance` | 3 | 宏观因果链主轴、6 字段静音笑点合同（`0.6–1.0s` 反应停顿）、写实材质下的动画化表演与闭嘴锁 |
| `series-memory-and-recovery` | 3 | `continuity-bible.json`, 跨集 `story-memory.csv` 人物知识防剧透门禁（`valid_from/valid_to`）、超时任务 `unknown` 幂等找回 |
| `delivery-and-mcp-handoff` | 7 | `dialogues.v1.json`, `--delivery` 哈希与溶解核验、导出画幅/SRT 预检、PySceneDetect 切点比对、`init_project.py`、离线粗剪/剪映/`shot-manifest.json`、子 Skill 与 MCP 桥接 |

**82** 项确定性检查类型实测分布（由 `python3 evals/check_evals.py --json` 输出）：
- `validator_gate`：**21** 项 CSV / 跨表 / 模型分镜 / 实媒交付门禁
- `unit_test`：**22** 项自动化 `unittest` 测试集
- `script`：**10** 项本地 Python / FFmpeg 离线工具
- `mcp_tool`：**5** 项 `dramake-mcp` stdio JSON-RPC 端到端工具绑定
- `reference`：**24** 项双语导演与模型路由参考规范

## 一键可复现的实测命令

克隆仓库后无需任何云端 API Key，直接运行以下全部验证命令：

```bash
# 1. 校验结构化 evals schema、141 条客观检查点与全部 51 处文件引用
python3 evals/check_evals.py --json

# 2. 运行全量单元与端到端测试（含 dramake-mcp、6 大可运行示例包、插件清单、CLI 与交付交接）
python3 -m unittest discover -s tests -v

# 3. 联合校验全部 13 份标准生产 CSV 模板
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

# 4. 核验多语言文档同步与确定性安装包完整性（< 300 KB）
python3 scripts/check_bilingual.py
python3 scripts/package_skill.py --verify
```

## 证据边界（脚本不能替代的环节）

离线确定性门禁验证的是计划完整性、预算与授权边界、文件哈希、导出画幅与字幕合规性、硬切一致性以及 MCP/NLE 契约结构；它**无法**替代外部视频生成模型的审美表演质量、情绪张力、口型自然度或零视觉伪影保证。

最终发布前始终必须基于真实成片完成：
1. 分页 12 帧带时间码接触表逐帧核验（`scripts/reference_frames.py sheets`）；
2. 物理接触点与运动方向的慢放抽查；
3. 静音播放确认画面叙事与喜剧可读性；
4. 实声播放与跨段 A-B 声线一致性核验；
5. 冷观众可理解性测试。
