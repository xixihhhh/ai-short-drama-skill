# 示例：打烊前十分钟——连续短剧合同

[English](README.en.md)

社区服务柜台十分钟后打烊。每集迫使一个普通人在眼前实际损失与长期逃避的关系之间做选择；固定员工也在一季中逐渐了解彼此。

## 连续剧约束

- 每集解决一个眼前选择；
- 季线维护关系、知识、承诺、债务、伤势、道具与后果；
- 员工可以把来客带到选择前，不能替对方做决定；
- 重复谜团或特殊规则必须有铺垫、可见证据、限制和后果；
- 悬念推进一项季线问题，但不能取代本集回报。

## 单集清单要求

- 本集目标与回报；
- 用一个可见事实推进季线问题；
- 关系前后状态；
- 重复规则的铺垫 → 使用 → 后果；
- 干预前的动机与关系接触；
- 不依赖前情解释也能通过冷观众测试；
- 场景、镜头、声线与连续性父子关系清晰。

## 可运行生产清单（离线校验）

本目录随包提供完整生产清单：
- [`block-manifest.csv`](block-manifest.csv) —— 4 个生成段（`B01`–`B04`，共 90.0 秒），将单集完整回报与季线钩子严格分离
- [`shot-plan.csv`](shot-plan.csv) —— 14 个内部镜头（`SE01`–`SE14`），含柜台不干预走位与后期文字板锁（`TP_CLOCK_01`、`TP_DEBT_01`）
- [`edit-timeline.csv`](edit-timeline.csv) —— 无缝衔接的 90.0 秒 9:16 主视频时间线
- [`story-memory.csv`](story-memory.csv) —— 跨集系列记忆表（`F01`–`F03`），记录 `valid_from/valid_to`、人物知识边界与 `resume_cursor`

克隆后可直接离线校验：

```bash
python3 scripts/validate_plan.py \
  --block-manifest examples/serialized-episode/block-manifest.csv \
  --shot-plan examples/serialized-episode/shot-plan.csv \
  --timeline examples/serialized-episode/edit-timeline.csv \
  --story-memory examples/serialized-episode/story-memory.csv
```
