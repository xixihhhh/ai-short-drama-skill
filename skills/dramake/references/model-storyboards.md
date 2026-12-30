# 五套模型分镜与时间节拍

[English](en/model-storyboards.md) · [可编辑样例](../assets/examples/model-shots.json) · [提示词模板和参数范围](../assets/templates/storyboard-profiles.json)

在安装后的 `dramake/` 目录运行。使用源码时先进入 `skills/dramake/`。

```bash
python3 scripts/validate_plan.py --model-shots assets/examples/model-shots.json --report-json -
```

复制一个镜头到自己的 `dramake.model-shots.v1` 文件，修改主体、开镜状态、运镜、动作节拍与收镜状态。每个有效镜头会输出一条带参考分工、台词和音效的提示词。报错的镜头不生成提示词。退出码 1 表示需要先处理 `issues`。MCP 的 `validate_plan` 用 `model_shots` 接收同一文件，结果在 `model_report`。

## 按镜头目标选模板

下表是 Dramake 在 2026 年 12 月 30 日采用的分镜范围，只覆盖部分生成模式。提交前请核实实际接口、模型 ID、素材授权和费用。校验过程全程离线，无法判断真实画面和声音质量。

| 预设 | 成片时长 | 提示词与控制点 |
| --- | --- | --- |
| [Seedance 2.6](https://docs.volcengine.com/docs/ark/create-video-generation-task-api?lang=zh) | 4–30 秒 | 分别指定形象、动作和声音参考，台词绑定可见说话人。最多 30 张图、10 段视频和 10 段音频。 |
| [Seedance 2.6 Flash](https://docs.volcengine.com/docs/ark/video-generation-tutorial?lang=zh) | 4–30 秒 | 用一次运镜预演动作和同步音效。最多 10 张图、5 段视频和 5 段音频。 |
| [Wan 3.0](https://help.aliyun.com/zh/model-studio/wan3-video-generation-api-reference) | 5–30 秒 | 收镜时核对服装和道具归属。首尾帧控制与混合参考分开使用。输入视频加输出不得超过 30 秒。 |
| [Kling 4.5](https://apimart.ai/zh/model/kling-v4-5-preview) | 10–45 秒 | 双关键帧模式填入首帧和尾帧，沿同一轴线写清从开场姿势到收尾姿势的连续动作。画幅按首帧构图。 |
| [MiniMax H3](https://platform.minimax.io/docs/api-reference/video-generation-v2-create) | 2–15 秒 | 选择 16:9 或 9:16，原生人声或接触音效与动作同步。标准 H3 从 4 秒起生成。2–3 秒的插镜请按 `trim_required` 提示裁掉尾部停留。 |

部分 Wan 和 Kling 接口允许更短的片段。Kling 链接对应一种预览服务。预设名称只用于本地选路。`duration_s` 填计划剪入成片的整数秒，`generate_s` 包括额外预留的尾部。31 秒的 Seedance 镜头会触发 `split_shot`，建议拆为 16 秒和 15 秒。把前一镜的收尾状态传给后一镜，各自从零秒重新排动作，再次校验。

## 绑定素材与声画

- 无参考素材使用 `t2v`，只用首图选择 `first_frame`，双关键帧选择 `first_last_frame` 并同时填写 `first_frame` 与 `last_frame`。Seedance 两种帧模式的画幅均填 `adaptive`。帧模式不能混填 `references`。
- Seedance 和 Wan 的混合参考使用 `r2v`。`references` 每项填写 `type`、`url` 与一个 `role`。类型可选 image、video、audio，视频和音频还要填 `duration_s`。两款 Seedance 的音视频单段为 2–30 秒，按类型各自合计不超过 30 秒。Wan 最多 10 张图、5 段视频和 5 段音频，音视频单段为 1–15 秒，按类型各自合计不超过 15 秒。
- 共享计划中的素材地址用 HTTPS 占位链接，去除账号、密码、查询参数和片段。不要放入签名链接或私人路径。样例使用保留域名，准备生成请求时再单独提供已授权的素材。
- 每镜使用唯一 `shot_id`。`beats` 从 `at_s: 0` 开始，严格递增且小于 `duration_s`。每个节拍都要有 `action`。`speaker` 与 `dialogue` 成对填写，音效填 `sfx`。关闭 `native_audio` 后请移除声音参考、台词及音效。这里的 Kling 和 H3 预设要求开启原生声音。
