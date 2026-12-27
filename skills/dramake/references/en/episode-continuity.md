# Episode continuity and localization

Run these commands from the installed `dramake/` directory. In the repository, start in `skills/dramake/`. The [two-episode example](../../assets/examples/continuity-bible.json) uses timed script lines and storyboard observations. No footage is needed to check the facts or create the two JSON files.

```bash
python3 scripts/validate_plan.py \
  --continuity-bible assets/examples/continuity-bible.json \
  --report-json output/continuity.json --report-markdown output/continuity.md

python3 scripts/render_roughcut.py assets/examples/last-letter/edit-timeline.csv \
  --continuity-bible assets/examples/continuity-bible.json --episode-id ep01 \
  --revision r2 --output-manifest output/shot-manifest.json
```

## Record what belongs in the shot

Declare a `series_id`, each character's permanent `speaker_id`, `wardrobe` and `injuries` list, and each key prop's `state` and `owner`. Use `[]` for no injuries and `"none"` for an unowned prop. Every owner must be a character ID or `"none"`.

List `episodes` in delivery order. An episode's optional `start_s` is on the series clock and defaults to the end of the previous episode. Its `shots` and `script` use episode-local seconds, including the start and excluding the end. Shot IDs can recur in later episodes. A line belongs to the shot in which it starts and may span cuts. A `dialogue_id` is unique across the series. Use letters, numbers, dots, colons, dashes or underscores, up to 128 ASCII characters. The prefix `local-` is reserved.

Put visible facts under `characters` and `props` at shot entry. The same fields on a script line are checked against that shot's entry state. Omit an off-camera fact to carry it forward. Optional `speaker_ids` on the shot lists permitted speaking voices at line onset. Record a change at the **end** of a shot with the previous value, the new value and the reason.

```json
{"group":"props","id":"letter","field":"owner","from":"mei","to":"jin","reason":"Mei hands the envelope to Jin"}
```

If the envelope returns to Mei without a recorded handoff, the report names the episode, shot, expected owner, observed owner and last accepted change. Fix the relevant observation or add a documented change, then rerun. Exit status 1 indicates conflicts. Use `--report-json -` for machine-readable stdout. MCP `validate_plan` accepts `continuity_bible` or discovers `continuity-bible.json` via `project_dir`. It returns `continuity_report` and `continuity_markdown` inline. A pass checks declared facts only. Inspect the actual image and sound separately.

## Keep one line across cuts

`--output-manifest` and `--out-dir` also save `dialogues.v1.json`. Use `--output-dialogues PATH` to override its location or request only the dialogue table. `shot-manifest.json` embeds the same `cutbridge.dialogues.v1` table. The example's first line runs from 1.6 to 3.4 seconds. It has one ID and two subtitle fragments split at 2.5 seconds. Each fragment keeps the full text. The table stores integer microseconds, the original speaker and speed-adjusted source intervals. An `asset_id` column can supply a persistent asset reference. The fallback identifies the source URI, without proving an unchanged file.

Choose a single timed source per edit.

- The selected episode's `script` supplies timing, speaker and ID. Keep the script on the current edit clock. A conflicting bible blocks export.
- With `--srt en.srt`, provide `--dialogue-map en.dialogues.csv` or keep that file beside the SRT for automatic discovery. Set a stable `--project-id` on every version and change `--revision` for each edit. Update the map if SRT numbering changes. Preserve IDs through translation or retiming and increment `semantic_revision` when meaning changes.
- Without SRT or a selected script, timed `caption`, `subtitle` and `dialogue` rows can supply `dialogue_text`, `dialogue_id`, `speaker_id` and `semantic_revision`. Audio without a transcript stays audio.

```csv
cue_index,dialogue_id,speaker_id,semantic_revision
1,ep01.promise,voice-mei,1
2,ep01.reply,voice-jin,1
```

An unbound SRT receives reproducible local IDs for the project and cue numbers. `identity: "local"` only joins fragments within the edit. Review the mapping before reusing translations or voice approvals across revisions. RevCut can import either JSON file, and CutBridge can read the full manifest. Each language track must contain one complete cue per original line.
