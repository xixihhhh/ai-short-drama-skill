# 跨集连续性校验与多语交接

在安装后的 `dramake/` 目录执行下面两条命令。使用源码时先进入 `skills/dramake/`。[两集样例](../assets/examples/continuity-bible.json)包含带时间的剧本和分镜记录。校验和生成两份 JSON 都可以离线完成，无需准备视频。

```bash
python3 scripts/validate_plan.py \
  --continuity-bible assets/examples/continuity-bible.json \
  --report-json output/continuity.json --report-markdown output/continuity.md

python3 scripts/render_roughcut.py assets/examples/last-letter/edit-timeline.csv \
  --continuity-bible assets/examples/continuity-bible.json --episode-id ep01 \
  --revision r2 --output-manifest output/shot-manifest.json
```

## 记录镜头里的事实

先填写 `series_id`，为每个角色固定 `speaker_id`、服装 `wardrobe` 和伤痕列表 `injuries`。没有伤痕写 `[]`。关键道具填写状态 `state` 和持有人 `owner`。持有人填写角色 ID，无人持有写 `"none"`。

按交付顺序列出 `episodes`。集的 `start_s` 对应全剧时间，省略时紧接上一集。`shots` 和 `script` 里的时间从本集零秒算起，含起点、不含终点。不同集可以复用镜头 ID。一句话可以跨镜，`shot_id` 指向开口时的镜头。`dialogue_id` 在全剧唯一，限 1 至 128 个英文字母、数字、点、冒号、连字符或下划线，保留前缀 `local-`。

在镜头或台词的 `characters`、`props` 中记录开镜时能看见的事实，未入镜的部分可以省略，状态会延续。镜头上可填 `speaker_ids`，列出允许在该镜头开始说话的声音。剧情导致的变化在镜头结束时生效，必须写清原值、新值和原因。

```json
{"group":"props","id":"letter","field":"owner","from":"mei","to":"jin","reason":"梅把信封递给了金"}
```

如果下一集信封无故回到梅手中，报告会指出集号、镜头、应由谁持有、实际记录和最后一次交接位置。修正记录或补上有依据的变化再校验。发现冲突时退出码为 1。程序读取结果可用 `--report-json -`。MCP 的 `validate_plan` 接受 `continuity_bible`，也能从 `project_dir` 查找 `continuity-bible.json`，直接返回 `continuity_report` 和 `continuity_markdown`。校验只覆盖填写过的事实，画面和声音还需审片。

## 审阅并应用修复 Patch

[冲突样例](../assets/examples/continuity-conflicts.json)把梅的外套、伤痕、信封归属、声音和跨镜台词的起始镜号写错了。第一条命令预期返回 1，并输出五处修改。检查后再执行第二条，它只会新建复验通过的副本。

```bash
python3 scripts/validate_plan.py --continuity-bible assets/examples/continuity-conflicts.json \
  --continuity-patch output/repair.json --report-json output/before.json

python3 scripts/validate_plan.py --continuity-bible assets/examples/continuity-conflicts.json \
  --apply-patch output/repair.json --patched-bible output/fixed.json --report-json -
```

`continuity_patch.edits` 逐字段记录集、镜、台词 ID、JSON Pointer 路径、原值和建议值。缺失的字段用 `add`，其余使用 `replace`。把同一镜的 `instruction` 交给 Claude 或 Codex，可要求它只修该镜。MCP 的 `continuity_patch` 工具先用 `continuity_bible` 预览，再把返回的对象原样放入 `patch` 参数，复验通过后得到内存中的 `patched_bible`。两个步骤都不写文件。

以已记录的角色、道具交接和角色声线为准。允许说话人列表缺少该角色时，建议保留其他人并补入该声线。台词挂错镜时优先保留完整起止时间并修正开口镜号。超出本集的尾点可以缩到集尾，同声重叠优先移动后一句的开口时间。审阅实际对白长度与口型后再交付。

只有填写了可信的 `approved_dialogue_id` 才能自动还原台词 ID。含糊的重叠、无依据的角色变化与未解决的问题列入 `unresolved`。有剩余冲突、补丁已变或目标文件已存在时，应用会停止。修正原始记录后重新生成补丁。也可打开[双语互动页](https://xixihhhh.github.io/ai-short-drama-skill/continuity-lab.html?lang=zh)，下载出错版本与 Patch，再用上面的命令复验。

## 一句对白跨镜时怎样交接

`--output-manifest` 和 `--out-dir` 会附带 `dialogues.v1.json`。用 `--output-dialogues PATH` 可指定路径或单独导出台词表。镜头清单内嵌同一份 `cutbridge.dialogues.v1`。样例第一句从 1.6 秒说到 3.4 秒，在 2.5 秒切镜。总表里只有一句，两个镜头各保留完整文本、同一 ID 和各自显示区间。总表用整数微秒保存时间，记录说话人和按变速换算的源素材区间。可用 `asset_id` 列指定固定的素材标识，默认标识只对应素材路径，无法证明文件没有被替换。

每版选用一个带时间的对白来源。

- 选择集数后，直接使用该集 `script` 的时间、说话人和 ID。剧本时间要与当前剪辑一致，存在连续性冲突时会停止导出。
- 使用 `--srt en.srt` 时，指定 `--dialogue-map en.dialogues.csv` 或把这个文件放在 SRT 旁边自动读取。不同版本沿用同一 `--project-id`，每次改剪更新 `--revision`。SRT 重排后要更新映射。翻译或调整时间保留 ID，语义变化时增加 `semantic_revision`。
- 未指定剧本或 SRT 时，时间线中的 `caption`、`subtitle`、`dialogue` 行可填写 `dialogue_text`、`dialogue_id`、`speaker_id` 和 `semantic_revision`。没有转写的音频只保留为音轨。

```csv
cue_index,dialogue_id,speaker_id,semantic_revision
1,ep01.promise,voice-mei,1
2,ep01.reply,voice-jin,1
```

普通 SRT 缺少固定 ID 时，按项目与字幕编号生成可复现的本版标识。`identity: "local"` 只用于本版拼接。跨版本复用翻译或配音审批前，先核实映射。RevCut 可读取任一 JSON，CutBridge 使用完整镜头清单。每种语言都按完整原句准备字幕，不要拆成多条。
