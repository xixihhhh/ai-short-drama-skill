# 示例：没人认领的晚餐——90 秒真人短剧

[English](README.en.md)

虚构制作清单示例，不宣称任何生成结果已是成片。

## 钩子与承诺

打烊时，服务员在唯一顾客对面放下第二只碗——门一响，她却躲了起来。

无声观看也应立刻产生问题；答案通过行为与道具铺垫，不靠手机文字或解释台词。

## 剧情段

| 段 | 时长 | 进入 → 内部节拍 → 退出 |
|---|---:|---|
| B01 提问 | 20–25 秒 | 空餐厅 → 第二只碗 → 顾客反应 → 服务员躲起 → 门铃响、顾客站起 |
| B02 误读冲突 | 20–30 秒 | 老人进入 → 顾客挡住座位 → 动作/反应冲突 → 服务员拿出寄存外套 → 顾客认出 |
| B03 重解释 | 20–25 秒 | 家庭物件连接两人 → 理解缺席亲人的安排 → 选择同桌 → 服务员端上共享菜 |
| B04 最后一记 | 8–12 秒 | 紧张沉默 → 熟悉的吃饭习惯呼应前文 → 克制释然，不用解释台词 |

## 锁定

- 每人在哪个节拍知道什么；
- 座位、视线、屏幕方向、碗数量、外套归属、门状态和光向；
- 导演意图与每段价值变化；
- 对白容量，禁止反复解释；
- 全场统一底噪和有连接的音乐结构；
- 冷观众必须理解第二只碗为什么出现，以及关系发生了什么变化。

## 可运行生产清单（离线校验）

本目录随包提供完整生产清单：
- [`block-manifest.csv`](block-manifest.csv) —— 4 个双时间尺度生成段（`B01`–`B04`，共 90.0 秒）
- [`shot-plan.csv`](shot-plan.csv) —— 14 个内部镜头（`LA01`–`LA14`），含物理接触合同与说话人绑定
- [`edit-timeline.csv`](edit-timeline.csv) —— 无缝衔接的 90.0 秒 9:16 主视频时间线
- [`cost-plan.csv`](cost-plan.csv) —— `plan-only` 预估预算表

克隆后可直接离线校验并估算请求量：

```bash
python3 scripts/validate_plan.py \
  --block-manifest examples/live-action-90s/block-manifest.csv \
  --shot-plan examples/live-action-90s/shot-plan.csv \
  --timeline examples/live-action-90s/edit-timeline.csv \
  --cost examples/live-action-90s/cost-plan.csv

python3 scripts/estimate_cost.py examples/live-action-90s/cost-plan.csv
```
