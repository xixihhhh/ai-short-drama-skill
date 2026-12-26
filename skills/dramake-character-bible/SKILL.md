---
name: dramake-character-bible
description: Build consistent character, creature, recurring-prop, location, and voice bibles with a duty-bearing reference dependency graph so faces, wardrobes, props, printed labels, and speaker voices never drift across AI video blocks.
license: MIT
metadata:
  author: Dramake contributors
  version: 1.2.0
  category: video-production
  tags: ai-video, character-consistency, prop-bible, voice-bible, reference-graph, short-drama
---

# Dramake: Character, Prop & Voice Bible

Lock every recurring visual and audio identity before video generation so video models never invent cast geometry, wardrobe topology, prop lettering, or speaker timbre on the fly. Fully self-contained for standalone use.

## When to Use

- Creating recurring human, pet, creature, anime/motion-comic, or branded-product masters.
- Stopping cross-scene mutations of stamps, phones, helmets, vehicles, or product labels.
- Unifying character voices across multiple blocks, native dialogue takes, or external dubbing.
- Designing character turnarounds, location sheets, prop plates, and reference dependency graphs.

## Step 1: Lock Medium & Content Profile

State the medium contract explicitly at the top of the bible:
- **Live Action**: real camera optics, skin/fabric/fur micro-texture, practical garment construction, physically motivated light. Never mix anime buzzwords.
- **2D / 3D Animation or Motion Comic**: explicit line weight, cel/painterly shading grammar, proportion ratios, color key. Never inject photorealistic lens negatives that break the medium.
- **Pets / Creatures / Branded Products**: lock species-authentic anatomy/behavior or exact product silhouette, label layout, and material finish.

## Step 2: Character & Creature Bible Schema (`character-bible.md`)

For every recurring character or creature, lock these mandatory fields:
- `character_id`, role, age/species, height & silhouette proportions.
- **Face & Distinctive Marks**: permanent asymmetric cues (hair parting, glasses, scar, fur pattern).
- **Wardrobe Topology**: exact collar, sleeves, fasteners, layering order, pockets, footwear (topology prevents coat/collar morphing).
- **Allowed Behaviors & Forbidden Mutations**: what the character physically does vs explicit drift bans (no extra fingers/tails, no costume swaps).
- **Voice Anchor (`voice_id`)**: linked 1:1 to `voice-bible.csv`.

## Step 3: Recurring Prop & Post Text-Plate Bible (`prop-bible.md`)

Inventory every recurring or story-critical object BEFORE storyboarding:
- `prop_id` (e.g., `PROP_LETTER_01`), scale relative to hand/body, material finish, neutral-light multi-view canonical sheet.
- **State Machine (`state_id`)**: explicit visual states (`sealed_star_wax -> opened_broken_wax -> wet_creased`) tracked across scenes.
- **Post Text Plates (`text_plate_id`)**: crisp logos, phone UI screens, price tags, receipts, and stamps MUST be kept out of raw AI video pixels and tracked/composited in post.

## Step 4: Reference Dependency Graph (Single Authority Rule)

Prevent reference overload by enforcing one authoritative asset per controlled dimension:

| Dimension | Authoritative Asset | `must_not_transfer` Example |
|---|---|---|
| **Identity & Wardrobe** | Neutral-light character master sheet | Ignore studio backdrop / pose grid |
| **Space & Lighting** | Approved location master frame | Ignore placeholder stand-in figures |
| **Motion / Material** | Clean motion or fur/fabric reference clip | Ignore source actor face or background |
| **Transient State** | Accepted parent block tail frame | Ignore late-frame noise; re-anchor face from master |

- Always state `EXACT CAST COUNT` when supplying multi-pose turnaround sheets so models never duplicate poses into extra characters.
- Approve one composition master frame before generating downstream storyboard panels.

## Step 5: Voice Bible Schema (`voice-bible.csv`)

Lock rights-cleared voice assets and forbid speaker cross-binding:

```csv
voice_id,character_id,language,accent,dialect,age_gender,timbre,pitch_center_range,speaking_rate,pause_pattern,emotional_baseline,emotional_range,mic_perspective,reference_asset,rights_status,forbidden_cross_bindings,notes
```

- Every recurring speaker gets a unique `voice_id` and clean mono dry reference stem (`rights_status`: `owned` / `licensed` / `synthetic-cleared`).
- Fill `forbidden_cross_bindings` with all other active `voice_id`s in the same scene.

## Deliverables & Optional CLI Check

- `character-bible.md`, `prop-bible.md`, `voice-bible.csv`, and reference-authority matrix.
- Optional CLI check (when full Dramake pack is installed):
  `python3 scripts/validate_plan.py --voice-bible voice-bible.csv`

## Full Suite & Next Sub-Skills

- Next in pipeline: `dramake-storyboard` (spatial blocking & block manifest) -> `dramake-wan3` / `dramake-seedance25`.
- Install the full Dramake pack (24 reference guides + 18 templates + offline validators):
  `npx skills add xixihhhh/ai-short-drama-skill --skill dramake-en`
- Reference docs on GitHub:
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/identity-voice-and-reference-locks.md
  - https://github.com/xixihhhh/ai-short-drama-skill/blob/main/skills/dramake/references/en/reference-graph-and-storyboard-images.md
