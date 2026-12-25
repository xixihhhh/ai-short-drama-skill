# 示例：夜班失物招领——单元剧

[English](README.en.md)

同一组夜班员工每集解决一件奇怪失物。角色和工作规则复用，每集独立完结，可在温暖、喜剧和悬疑之间变化。

## 单集合同

- 前三秒由失物造成视觉异常；
- 一人遵守规章，一人追随人情线索，冲突让问题升级；
- 提前种下的关系或动机让物件含义反转；
- 解决改变一段关系，并最多更新一项季线事实；
- 以固定收尾仪式结束。

## 样例：从未淋湿的雨伞

暴雨中，一把完全干燥的旧伞被送来。无需监控画面或屏幕文字；弯曲伞尖、可后期合成的干车票和两名说法矛盾的来客负责铺垫。看似主人要求毁掉雨伞，拾到者坚持归还。揭示重解释干燥伞布：雨伞一直被藏在外套里，用来保护伞柄内的手绘画。员工的选择让画回到收件人手里，最后漏雨的天花板终于把伞打湿。

揭示必须由早期持伞方式、异常重量和收件人习惯支撑，不能最后一句临时发明背景。

## 可运行生产清单（离线校验）

本目录随包提供完整生产清单：
- [`block-manifest.csv`](block-manifest.csv) —— 4 个 30 秒单元剧长段（`B01`–`B04`，共 120.0 秒），含道具与后期文字板锁（`TP_TICKET_01`）
- [`shot-plan.csv`](shot-plan.csv) —— 15 个内部镜头（`AN01`–`AN15`），含多人说话人绑定、物理接触与固定收尾仪式
- [`edit-timeline.csv`](edit-timeline.csv) —— 无缝衔接的 120.0 秒 9:16 主视频时间线

克隆后可直接离线校验：

```bash
python3 scripts/validate_plan.py \
  --block-manifest examples/anthology-episode/block-manifest.csv \
  --shot-plan examples/anthology-episode/shot-plan.csv \
  --timeline examples/anthology-episode/edit-timeline.csv
```
