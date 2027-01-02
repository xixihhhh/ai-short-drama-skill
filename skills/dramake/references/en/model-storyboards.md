# Timed storyboards for fourteen video presets (with LTX-2.5 Fast/Pro, license_tier & retired-model guard)

[简体中文](../model-storyboards.md) · [Editable shots](../../assets/examples/model-shots.json) · [Prompt patterns and limits](../../assets/templates/storyboard-profiles.json)

From the installed `dramake/` directory, or `skills/dramake/` in the repository, run the following offline check.

```bash
python3 scripts/validate_plan.py --model-shots assets/examples/model-shots.json --report-json -
```

Copy a shot into your own `dramake.model-shots.v1` file. Change the subject, entry and exit states, camera move and timed actions. Each valid shot emits an ordered prompt with its aligned official Model ID, reference roles, and synchronized speech and effects. A failing shot has no prompt. Exit 1 means review `issues` before proceeding. The MCP tool `validate_plan` accepts the same file via `model_shots` and returns `model_report`.

## Choose the shot

These are Dramake planning limits as of 2027-01-02 covering **14 active presets** (all tagged `lifecycle: "active"`, `license_tier`, and `provenance_disclosure`). They cover a subset of generation modes. Verify the specific endpoint, model ID, commercial license terms, and cost at submission. The validator makes no requests and does not inspect pixels or audio.

| Preset | Official Model ID | License Tier (`license_tier`) | Edited length | What the prompt controls |
| --- | --- | --- | --- | --- |
| **HappyWan (Wan 4.0)** (Alibaba Tongyi Wanxiang × HappyHorse) | `happywan` (OpenRouter / NodeReel: `alibaba/happywan`, fal: `alibaba/happy-wan/text-to-video`, optional `happywan-prime`) | `commercial-api` | **2–45s** | Single-pass **45s** continuous one-takes (50% longer than Wan 3.0, ideal for uninterrupted long drama dialogues); `480p/720p/1080p` 24fps; native 30+ languages & regional dialects + BGM + SFX; up to **70 total** refs (`image: 50`, `video: 10`, `audio: 10`); supports `video_edit` & `video_extend`; prompt up to 25,000 chars. |
| [Seedance 2.6](https://docs.volcengine.com/docs/ark/create-video-generation-task-api?lang=zh) | `doubao-seedance-2-6-261215` | `commercial-api` | 4–30s | Give image, motion and voice separate jobs. Bind dialogue to the visible speaker. Up to 30 images, 10 videos and 10 audio clips. |
| [Seedance 2.6 Flash](https://docs.volcengine.com/docs/ark/video-generation-tutorial?lang=zh) | `doubao-seedance-2-6-flash-261215` | `commercial-api` | 4–30s | Rehearse a single camera move with timed Foley. Limit references to 10 images, 5 videos and 5 audio clips. |
| **MAGI-2** (Sand.ai 482B MoE) | `sand-ai/magi-2/text-to-video` | `open-weights-apache2` | 4–30s | Apache-2.0 open weights; native 1080p 25fps with 44.1kHz stereo native audio; up to 20 combined image/video/audio refs; prompt time-interval multi-cut switching (`[0-4s] ... [4-10s] ...`). |
| **MAGI-2.5** (Sand.ai Hosted Flagship) | `sand-ai/magi-2.5/text-to-video` | `commercial-api` | 4–30s | Native 1080p 25fps single-pass dialogue/Foley/ambience/score; up to 50 images + 10 videos + 10 audio clips (70 total refs); adds `video_edit` & `video_extend` plus time-interval cuts. |
| **Meta Muse Video 2** | `meta/muse-video-2` | `commercial-api` | 4–30s | **Native 720p 24fps only** (requesting `1080p`/`4K` emits an `upscale_required` post-upscale reminder); 6 aspect ratios (`16:9`/`9:16`/`1:1`/`4:3`/`3:4`/`21:9`); quoted + timecode dialogue directing & voice timbre ref; up to 20 reference images; `continue-video` continuation. |
| **Veo 3.1** (Google) | `google/veo-3.1` | `commercial-api` | **4 / 6 / 8s (discrete)** | Strict discrete duration check (5s/7s raises `duration_discrete`; >8s splits into 4/6/8s slots); cinematic audiovisual quality with first/last-frame control. |
| **Vidu Q3** (Shengshu) | `vidu/vidu-q3` | `commercial-api` | 1–16s | Strong multi-image character lock (up to 7 reference images) with `zh`/`en`/`ja` trilingual native audiovisual output. |
| **LTX-2.5 Fast** (Lightricks Open Weights) | `fal-ai/ltx-2.5/text-to-video/fast` (MuxGate: `ltx-2.5-fast`, ComfyUI: `comfyui/ltx-2.5`) | `open-weights-community` | **2–20s** | Up to **1440p**, native multi-shot cuts (`[0-5s] ...`) + synchronized audio + **Audio-to-Video (`a2v`)**; verify LTX Community License revenue terms or pass `--commercial-safe-only` for commercial ads / overseas dramas. |
| **LTX-2.5 Pro** (Lightricks Open Weights) | `fal-ai/ltx-2.5/text-to-video/pro` (MuxGate: `ltx-2.5-pro`, ComfyUI: `comfyui/ltx-2.5`) | `open-weights-community` | **2–10s** | **720p / 1080p** (`upscale_required` above 1080p), **DFR fine-face & short-text fidelity** + native audio + `a2v`; governed by the LTX Community License. |
| **LTX-2** (Lightricks Open DiT) | `fal-ai/ltx-2/text-to-video/fast` | `open-weights-community` | 2–20s | Local/low-cost open-weights single-pass 4K 50fps audiovisual DiT; ComfyUI-friendly. |
| [Wan 3.0](https://help.aliyun.com/zh/model-studio/wan3-video-generation-api-reference) | `wan3.0-video` | `commercial-api` | 5–30s | Hold wardrobe and prop state through the final beat. Use frame locks or mixed references separately. Input video plus output must fit 30s. |
| [Kling 4.5](https://apimart.ai/zh/model/kling-v4-5-preview) | `kling-v4-5` | `commercial-api` | 10–45s | In `first_last_frame`, describe a single physical move between both supplied keyframes, with a stable axis and final pose. Plan for the opening frame's shape. |
| [MiniMax H3](https://platform.minimax.io/docs/api-reference/video-generation-v2-create) | `minimax/video-h3` | `commercial-api` | 2–15s | Use 16:9 or 9:16 and native sound. Align a voice or contact effect to the action. Standard H3 starts at 4s. For a 2–3s insert, follow `trim_required` and trim the generated hold. |

`duration_s` is the intended edit length in whole seconds. `generate_s` includes any required extra tail. Uninterrupted 31–45s dialogue one-takes route cleanly to **HappyWan (Wan 4.0)** without splitting; shots above 45s on HappyWan (e.g. 46s) trigger `split_shot` into balanced 23s + 23s parts. Veo 3.1 only accepts discrete 4s, 6s, or 8s slots: 5s or 7s emits `duration_discrete`, and durations above 8s emit a discrete 4/6/8s split plan (with a 1s edit trim note when odd). Preserve the first exit as the second entry, retime each part's beats from zero, then check both shots again.

## Retired-model guard (`deprecated_models`)

- OpenAI Sora API (`sora`, `sora-2`, `sora-2-pro`) shut down on **2026-09-24**.
- Both `model_shots.py` and `budget_router.py` reject those identifiers with an explicit `deprecated_model` error citing the shutdown date and recommending active alternatives: `seedance-2.6`, `muse-video-2`, `magi-2`, `magi-2.5`, or `veo-3.1` (plus `happywan` for 45s continuous one-takes).

## Bind media and sound

- Choose `t2v` without media, `first_frame` with the opening image only, or `first_last_frame` with both `first_frame` and `last_frame`. Use `adaptive` in both Seedance frame modes. Do not add `references` to a frame mode.
- Continuation and editing modes (`continue-video` on Muse Video 2; `video_edit` / `video_extend` on HappyWan and MAGI-2.5) require an HTTPS `source_video` placeholder, stay mutually exclusive with keyframes, and optionally accept canon `references` within model limits.
- Use `r2v` for mixed references: each entry needs `type`, `url`, and one `role`. Both HappyWan and MAGI-2.5 allow up to 50 images + 10 videos + 10 audio clips (70 total); Seedance 2.6 allows 30 images / 10 videos / 10 audio clips; MAGI-2 caps **combined** image+video+audio references at 20; Muse Video 2 allows up to 20 reference images plus 5 voice-timbre clips; Vidu Q3 allows up to 7 character images; Wan 3.0 requires input video plus output <= 30s.
- Use HTTPS placeholders without credentials, query strings or fragments in shared plans. Never include signed links or private paths.
- Audio-to-Video (`a2v` on LTX-2.5 Fast / Pro) requires an HTTPS `source_audio` placeholder and `native_audio: true`, kept separate from `references` and `source_video`.
- Commercial ad and overseas drama budgets can pass `--commercial-safe-only` to `budget_router.py` to route strictly to `commercial-api` or `open-weights-apache2` models while propagating `license_tier` and `provenance_disclosure` into ClipForge, MuxGate, and NodeReel manifests.
- Use a unique `shot_id`. Start `beats` at `at_s: 0`, increase times strictly and stay below `duration_s`. MAGI-2, MAGI-2.5, and LTX-2.5 Fast / Pro accept optional non-overlapping `end_s` bounds to compile `[0-4s] ... [4-10s] ...` multi-cut prompts; HappyWan, MAGI-2.5, and Muse Video 2 accept optional `music` cues when `native_audio` is true; Muse Video 2 compiles quoted + timecode dialogue. When `native_audio` is false, omit voice references, spoken lines, sound effects, and score.
