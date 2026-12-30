# Timed storyboards for five video presets

[简体中文](../model-storyboards.md) · [Editable shots](../../assets/examples/model-shots.json) · [Prompt patterns and limits](../../assets/templates/storyboard-profiles.json)

From the installed `dramake/` directory, or `skills/dramake/` in the repository, run the following offline check.

```bash
python3 scripts/validate_plan.py --model-shots assets/examples/model-shots.json --report-json -
```

Copy a shot into your own `dramake.model-shots.v1` file. Change the subject, entry and exit states, camera move and timed actions. The command prints an ordered prompt per valid shot, with reference roles and synchronized speech and effects. A failing shot has no prompt. Exit 1 means review `issues` before proceeding. The MCP tool `validate_plan` accepts the same file via `model_shots` and returns `model_report`.

## Choose the shot

These are Dramake planning limits as of 2026-12-30. They cover a subset of generation modes. Verify the specific endpoint, model ID, rights and cost at submission. The validator makes no requests and does not inspect pixels or audio.

| Preset | Edited length | What the prompt controls |
| --- | --- | --- |
| [Seedance 2.6](https://docs.volcengine.com/docs/ark/create-video-generation-task-api?lang=zh) | 4–30s | Give image, motion and voice separate jobs. Bind dialogue to the visible speaker. Up to 30 images, 10 videos and 10 audio clips. |
| [Seedance 2.6 Flash](https://docs.volcengine.com/docs/ark/video-generation-tutorial?lang=zh) | 4–30s | Rehearse a single camera move with timed Foley. Limit references to 10 images, 5 videos and 5 audio clips. |
| [Wan 3.0](https://help.aliyun.com/zh/model-studio/wan3-video-generation-api-reference) | 5–30s | Hold wardrobe and prop state through the final beat. Use frame locks or mixed references separately. Input video plus output must fit 30s. |
| [Kling 4.5](https://apimart.ai/zh/model/kling-v4-5-preview) | 10–45s | In `first_last_frame`, describe a single physical move between both supplied keyframes, with a stable axis and final pose. Plan for the opening frame's shape. |
| [MiniMax H3](https://platform.minimax.io/docs/api-reference/video-generation-v2-create) | 2–15s | Use 16:9 or 9:16 and native sound. Align a voice or contact effect to the action. Standard H3 starts at 4s. For a 2–3s insert, follow `trim_required` and trim the generated hold. |

Wan and Kling endpoints can accept shorter clips than these production presets. The Kling link describes one preview service. Preset names are local identifiers. `duration_s` is the intended edit length in whole seconds. `generate_s` includes any required extra tail. A 31s Seedance shot triggers `split_shot` with 16s and 15s parts. Preserve the first exit as the second entry, retime each part's beats from zero, then check both shots again.

## Bind media and sound

- Choose `t2v` without media, `first_frame` with the opening image only, or `first_last_frame` with both `first_frame` and `last_frame`. Use `adaptive` in both Seedance frame modes. Do not add `references` to a frame mode.
- Use `r2v` for Seedance or Wan. Each entry in `references` needs `type` (image, video or audio), `url` and one `role`. Video and audio also need `duration_s`. For both Seedance profiles each clip runs 2–30s, with separate 30s totals for video and audio. For Wan allow 10 images, 5 videos and 5 audio clips, with each timed medium lasting 1–15s and separate 15s totals.
- Use HTTPS placeholders without credentials, query strings or fragments in shared plans. Never include signed links or private paths. The examples use reserved domains. Supply actual approved assets separately when you prepare a request.
- Use a unique `shot_id`. Start `beats` at `at_s: 0`, increase times strictly and stay below `duration_s`. Give each beat an `action`. Supply `speaker` with `dialogue` and optionally `sfx`. When `native_audio` is false, omit voice references, spoken lines and sound effects. These Kling and H3 presets require native audio.
