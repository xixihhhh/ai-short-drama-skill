# Model Router

For the January 2, 2027 planning ranges covering all 14 active presets (HappyWan / Wan 4.0, Seedance 2.6 / Flash, MAGI-2 Apache-2.0 / MAGI-2.5, Meta Muse Video 2, Veo 3.1, Vidu Q3, Lightricks LTX-2.5 Fast / Pro, LTX-2, Wan 3.0, Kling 4.5, MiniMax H3) with full `license_tier` metadata plus retired Sora interception, start with [Model storyboards](model-storyboards.md).

Route from required capability first, then compare providers, price, queue time, and user preference. Names below describe tested model families; always inspect the current endpoint schema. A launch page describes the family; the live schema controls this exact request.

## Runtime capability resolver

For every new project, or when a model card is more than 14 days old:

1. list models on the user's actual surface and resolve the exact model ID;
2. fetch its schema, required fields, enums, incompatibilities, and prompt limit;
3. verify duration, resolution, ratio, frame rate, audio, reference counts and total durations, and whether input video consumes output duration;
4. verify billing unit, queue, polling/recovery, upload visibility, and retention;
5. use a dry run when available, then one representative low-cost request;
6. record documented capability and observed behavior separately with dates and sources.

Never copy exact parameters from another aggregator, an old screenshot, or an older family member. A capability absent from the active surface is unavailable for this run.

| Need | First route to test | Why | Watch for |
|---|---|---|---|
| 20–30s narrative block | Wan 3-class long I2V/R2V | Fewer external joins; native audio options | Late-block identity, anatomy, wardrobe, and style drift |
| Rich image/video/audio referencing | Seedance 2.5-class R2V | Broad multimodal control; edit/extend options | Higher cost and over-constrained references |
| Reference-audio or dialogue repair | Seedance 2.5-class audio-aware route | Voice/timing can be part of generation | Confirm audio-only/mixed-reference rules per provider |
| 4–15s balanced dialogue or transition | Seedance 2.0-class | Shorter controlled multimodal shots | More external joins in long films |
| Cheap tests and alternates | Seedance 2.0 Fast-class | Lower-cost iteration | Do not waive final QA |
| 4–15s hero action or first/last lock | MiniMax H3-class I2V/R2V | Selective high-motion/high-resolution insert | Not economical for every ordinary shot |
| 5–15s multi-shot or element binding | Kling 3 Omni-class | Multi-shot, element binding, and keyframe bridges can reduce external calls | Sub-shot overload, surface differences, uncontrolled internal cuts |
| 30–45s uninterrupted long-take dialogue / 70 refs / 30+ dialects | HappyWan (Alibaba Wanxiang × HappyHorse, Wan 4.0; optional `happywan-prime`) | Up to 45s single-pass (avoids splitting), `480p/720p/1080p` 24fps, 50 img / 10 vid / 10 aud (70 refs), `video_edit`/`video_extend`, 25,000-char prompt, 30+ languages & dialects + BGM + SFX | Script 6–9 timed beats and inspect final-third drift; map surface IDs explicitly (DashScope `happywan`, OpenRouter `alibaba/happywan`, fal `alibaba/happy-wan/text-to-video`) |
| 4–30s multi-cut 1080p 25fps stereo | MAGI-2 (482B MoE) / MAGI-2.5 (hosted flagship) | Native 1080p 25fps audiovisual with prompt time-interval cuts (`[0-4s] ...`); MAGI-2 caps combined refs at 20, MAGI-2.5 scales to 70 refs + `video_edit`/`video_extend` | Conform 25fps explicitly when intercutting with 24fps clips; keep physical chains bounded |
| High-value 4–30s dialogue & continuation | Meta Muse Video 2 (`meta/muse-video-2`) | Quoted + timecode dialogue directing, voice timbre refs, up to 20 images, `continue-video`, 6 aspect ratios & `$0.08/s` configurable reference tier | **Native 720p 24fps only** — plan external post upscaling for 1080p/4K delivery |
| 4/6/8s cinematic hero shots | Veo 3.1 (`google/veo-3.1`) | High-cinema lighting, native audiovisual, first/last-frame locking | Accepts discrete 4s / 6s / 8s durations only; split or trim other lengths |
| 1–16s multi-image cast lock & zh/en/ja audio | Vidu Q3 (`vidu/vidu-q3`) | Up to 7 character images with strong identity lock and trilingual zh/en/ja native audio | Split scenes longer than 16s with carried exit state |
| Multi-shot open-weights / Audio-to-Video & DFR | LTX-2.5 Fast / Pro (Lightricks community open weights) | Fast: 2–20s up to 1440p with native multi-shot cuts & `a2v`; Pro: 2–10s 720p/1080p DFR fine-face & short-text fidelity (`open-weights-community`) | Verify LTX Community License revenue terms or run `budget_router.py --commercial-safe-only` for commercial ad / overseas delivery |
| Local / open-source single-pass audiovisual | LTX-2 (Lightricks open DiT) | Single-pass 4K 50fps, ComfyUI-friendly, `$0.00/s` local or low-cost cloud (override via `--rates`, `open-weights-community`) | Benchmark VRAM, latency, and mouth lock on one shot before batching |
| Static masters or keyframes | High-fidelity image generation/editing | Lock identity, geometry, place, and clean text plates before motion | Contact-sheet duplication and bad masters propagating into video |

> **Retired-Model Guard**: OpenAI Sora API (`sora`, `sora-2`, `sora-2-pro`) shut down on 2026-09-24. Dramake's storyboard validator and budget router block those IDs automatically and recommend `seedance-2.6`, `muse-video-2`, `magi-2`, `magi-2.5`, or `veo-3.1`.

As of the 2026-08 documented snapshot: Wan 3 supports up to 30 seconds, multimodal reference, and native audio; Seedance 2.5 supports up to 30 seconds, extension, flexible reference, and editing; the Seedance 2.0 paper documents 4–15 second native audiovisual generation; MiniMax H3's launch describes up to 15 seconds, native stereo, and up to 2K; Kling 3.0 public material emphasizes multi-shot and element binding. A surface may expose only part of the family capability, so its live schema remains authoritative.

## Wan 3 reference-driven long dialogue blocks

When the active surface actually exposes Wan 3-class `reference-to-video`, mixed image/video/audio references, and native audio, test it for 20–30-second two-person or multi-character continuous performances:

1. Provide a separate identity/wardrobe master image for each recurring character and bind `Image 1 → Character A`, `Image 2 → Character B` explicitly in the prompt.
2. Add a short video reference only when action or material control matters. Give it one primary job—fur/material behavior, motion language, or photographic medium—instead of asking one asset to control everything.
3. Derive one clean, music-free, reverb-free endpoint-compatible clip from each character's voice master. Bind `Audio 1 → Character A`, `Audio 2 → Character B` and forbid cross-binding.
4. Choreograph one complete continuous scene with several dialogue turns instead of one request per line. Time-code speaker, concurrent action, listener reaction, and resulting state.
5. State that native output audio contains dialogue, Foley, and scene ambience only, with no non-diegetic background music and no singing. Add one coherent score in post and rebuild ambience continuity.

References express control intent, not a guarantee. Images intend to lock identity/wardrobe; video intends to lock motion/material/medium; audio intends to lock voice, manner, and timing. Validate actual output with identity, voice, lip-sync, wording, and action A/B review.

As of 2026-08-25, the official Wan 3 API documentation exposes mixed reference images, videos, and audio, output up to 30 seconds, a native-audio switch, and tiers including 720P and 16:9. It also states that reference mode is mutually exclusive with `first_frame`/`last_frame`. With reference-video input, total input-video duration plus output duration must be no more than 30 seconds, so a request with video reference cannot also assume a full 30-second output. Prefer R2V when identity, voice, and natural performance dominate; choose first/last-frame mode when exact boundary composition dominates. Re-check every other execution surface.

## Self-hosted audiovisual trial

The official LTX-2.5 image-to-video pipeline can condition on a starting image and generate video and audio together. Its weights use the LTX-2.x Community License. The model card was checked on 2026-11-20. Dramake has no recorded quality benchmark for this model yet. If the hardware is available, try one dialogue reaction shot using the same first frame, line, and target duration as the current route. Compare who starts speaking, whether the listener's mouth stays closed, whether the line is complete, and how wardrobe and framing hold up at the end. Record both clips, elapsed time, peak memory, and acceptance results in the model card before selecting a route for the remaining shots. [Official model card and inference examples](https://huggingface.co/Lightricks/LTX-2.5)

## Routing questions

1. What duration is natively supported?
2. Can it accept canonical image plus accepted state frame?
3. Is first/last-frame mode mutually exclusive with references?
4. Are image, video, and audio reference roles explicit?
5. Does it generate dialogue/audio, and can music be disabled?
6. Can it return a last frame, edit, extend, or lip-sync?
7. Which resolutions are native versus upscaled?
8. What are current price, queue time, retry policy, and storage terms?

Also verify that the exact model ID still exists, how asynchronous jobs are recovered, and whether any prompt/parameter/reference/schema change invalidates confirmation.

Create one editable [model-card.yaml](../../assets/templates/model-card.yaml) for every available route. Treat the active API/UI as the parameter truth. If duration, resolution, reference limits, pricing, or prompt dialect are unknown, use a conservative profile and do not guess.

## Provider neutrality

The same model may be available through official products, aggregators, APIs, web apps, or MCP servers. Store provider adapters outside the creative manifest. The manifest should request capabilities such as:

```yaml
needs:
  duration_seconds: 30
  aspect_ratio: 9:16
  native_audio: true
  reference_images: 2
  reference_audio: 1
  first_frame: false
  last_frame: false
  reference_frame_mode_compatibility: exclusive
  edit_or_extend: preferred
```

Then select a currently available endpoint that satisfies it. Never require one vendor in the core skill.

## Tested observations, not guarantees

- In a 2026-08 local project, Wan 3 regular 30-second outputs contained 2–4 internal scene changes and reduced the number of external joins. Prompts still required 4–6 timed beats.
- In the same project, tail-frame chaining improved the next opening but did not prevent later wardrobe or anatomy drift.
- Seedance 2.0-family short clips with native audio still required post-production sound continuity.

For native audiovisual models such as current MiniMax H3 routes, explicitly compile visual timeline, synchronized dialogue/diegetic sound, overall soundscape, and non-diegetic music policy. A reference asset must have one primary controller role such as identity, action, camera, environment, timing, or audio.

Record new evidence in a dated benchmark entry and update routing only after repeated results.

## Reusable patterns from public projects

- Lock character masters and a still storyboard before asking video to create motion, without forcing one still per beat onto a subjective one-take.
- Treat single-shot, internal multi-prompt cuts, and first/last keyframe bridges as different production modes.
- Save prompt, model version, references, parameters, timing, cost, and outputs for every request as a recoverable audit trail.
- Preview the exact request before submission; reconfirm after a request-body change; recover timed-out jobs before resubmitting.

These methods still require validation against real project output; inclusion in the workflow is not a quality guarantee.
