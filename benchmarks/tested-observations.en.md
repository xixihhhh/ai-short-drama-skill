# Anonymized Tested Observations

These are anonymized observations from local experiments on 2026-08-24/25. They are not universal rankings and do not contain private media, API keys, request IDs, or execution-surface URLs.

## Fragmented short-block experiment

- 36 clips, approximately five seconds each.
- 12 blocking, 8 severe, 3 minor, and 13 individually acceptable visual/physical assessments.
- Severe or blocking rate: 20/36 = 55.6%.
- Individually acceptable clips still lacked designed entry/exit action, axis, and motivated joins, so acceptance did not imply a coherent film.

**Workflow change:** prefer longer story blocks when appropriate; require accepted state transfer and narrative cold-viewer QA.

## Thirty-second long-block experiment

- Four completed 720×1280, 30fps, ~30.023s clips were available for review; the planned full 120-second film was not completed and is not claimed as validated.
- Scene detection showed 2–4 internal changes per clip.

**Workflow change:** a 30-second request is a container for 4–6 time-coded beats and motivated internal cuts—not one vague action.

## Style experiment

- “soft fantasy,” “storybook,” “rounder cute proportions,” and similar medium language produced animation/CG drift.
- “live-action hybrid realism,” real fur, practical wardrobe, real-scale interiors, photographic lenses, and explicit negative media constraints produced more realistic materials.

**Workflow change:** put cuteness in performance, species behavior, scale, and timing; avoid animated-render vocabulary unless animation is explicitly desired.

## Tail-frame chaining

- An accepted tail frame improved roof/light/yarn-direction continuity at the next opening.
- Later in the same long block, a cat adopted prolonged human-like posture and a short cape expanded into a sweater-like garment.

**Workflow change:** use accepted tail state plus canonical identity/material anchor and re-anchor regularly; a tail frame cannot guarantee the whole future block.

## Native audio concatenation

- Twenty short native-audio units had integrated loudness spanning -25.83 to -16.93 LUFS, a difference of 8.9 LU.
- Some half-second boundary RMS changes exceeded 30 dB, with one observed around 40 dB.

**Workflow change:** preserve useful native dialogue/Foley, but rebuild continuous ambience, score, loudness, and J/L bridges in post.

## Narrative versus technical QA

A technically improved cut still failed a cold-viewer test: the causal story, protagonist role, setup, and ending were unclear.

**Workflow change:** narrative comprehension is an independent P0 gate. Technical approval cannot promote an unreadable story.

## Recurring props, physical action, and impact shots

- In one finished-cut review, recurring stamp/measurement props changed geometry between blocks and their printed copy mutated.
- The prompt requested reversing, veering, and worn-object detachment, while observed pixels continued forward and never showed the key state change.
- Story action was broadly coherent, but collisions and other peaks stayed in distant observer coverage without a sensory peak from scale, approach, endpoint, or consequence.

**Workflow change:** lock recurring/text props and post text plates before storyboarding; compile key physics into start, control input, world/screen vector, visible phases, and end state, then accept observed pixels rather than prompt intent; reserve setup—approach—impact—camera response—consequence hero coverage for selected hooks, collisions, and climaxes.

## December 2026 Notes & Trial Status (Evidence Boundaries)

The notes below separate **documented capability** from **local trial status**. They are not permanent model rankings and never imply unverified film-level quality.

### Kling 3 Omni (Multi-shot & element binding)

- **Documented capability & routing status (2026-12):** Worth testing for 5–15s internally choreographed multi-shot clips, element binding, and first/last keyframe bridges to reduce external seams. Exposed parameter subsets vary significantly across aggregators, so always inspect the live runtime schema first.
- **Workflow change:** Enforce a strict per-sub-shot event-load budget and inspect internal cuts against directorial intention before promoting to hero scenes.

### LTX-2.5 Self-Hosted Status (Local audiovisual I2V)

- **Model card checked (2026-11-20, reviewed 2026-12):** The official image-to-video pipeline generates synchronized video and audio from a starting frame under the LTX-2.x Community License. Dramake does not yet claim a large-scale benchmark score for LTX-2.5; integrate it via the **single-shot A/B trial protocol**.
- **Workflow change:** On local GPU hardware, run one dialogue-reaction trial with the exact same first frame, line, and target duration as your cloud baseline; log speaker binding, listener closed-mouth state, tail wardrobe stability, latency, and peak VRAM in the model card before batching.

### KittenTTS 2 Mini (CPU local narration trials)

- **Trial / verification status (2026-11/12):** Int4 weights run locally on CPU for rough-cut timing and narration trials across 16 languages including French, German, and Japanese; Mandarin projects still require a separate Chinese voice model.
- **Workflow change:** Record the chosen built-in voice identifier in `voice-bible.csv` and place rendered WAVs on an isolated narration stem rather than baking them into ambience or score.

### Seedance 2.5 & Wan 3.0 / 3.0 Prime (Long-block dialogue & repair split)

- **Documented capability & production split (2026-12):** Route 20–30s multi-beat narrative blocks and reference-driven multi-speaker native dialogue to **Wan 3.0 / 3.0 Prime** first, enforcing R2V vs first/last-frame exclusivity, input-video duration budgeting, and late-block drift checks. Route high-value 15–30s multimodal dialogue, voice-reference continuity, and surgical `edit`/`extend` repairs to **Seedance 2.5** so local defects do not trigger full-block rerolls.
- **Workflow change:** Across both routes, request clean native stems (dialogue, Foley, scene ambience only—no non-diegetic BGM), and require 12-frame paged contact sheets plus human A/B audio QA before unlocking child blocks.
