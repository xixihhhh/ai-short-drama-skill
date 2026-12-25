# Example: The Unclaimed Dinner — 90s Live-Action Short

Fictional production-manifest example. No generated output is claimed as a finished film.

## Hook and promise

At closing time, a restaurant server places a second bowl opposite the only customer—then hides when the door opens.

The silent question is immediate; the reveal must be planted through behavior and props rather than phone text or exposition.

## Story blocks

| Block | Duration | Entry → internal edit beats → exit |
|---|---:|---|
| B01 Question | 20–25s | empty restaurant → second bowl → customer reacts → server hides → bell rings and customer stands |
| B02 Misread conflict | 20–30s | elderly stranger enters → customer blocks the seat → argument through action/reaction → server reveals a stored coat → customer recognizes it |
| B03 Reinterpretation | 20–25s | planted family object connects them → both realize the absent relative arranged the meeting → choice to sit together → server serves one shared dish |
| B04 Button | 8–12s | tense silence → one familiar eating habit matches the earlier setup → restrained relief, not explanatory dialogue |

## Production locks

- Who knows which fact at each beat.
- Seating geography, eyelines, screen direction, bowl count, coat ownership, door state, and light direction.
- Exact dialogue capacity; no repeated explanation.
- One room-tone bed and music cue across all blocks.
- Cold viewer must infer why the second bowl was placed and what changed.

## Runnable Production Pack (Offline Validation)

Bundled manifests in this directory:
- [`block-manifest.csv`](block-manifest.csv) — 4 dual-timescale blocks (`B01`–`B04`, 90.0s total)
- [`shot-plan.csv`](shot-plan.csv) — 14 internal shots (`LA01`–`LA14`) with contact physics & speaker locks
- [`edit-timeline.csv`](edit-timeline.csv) — gapless 90.0s 9:16 main video timeline
- [`cost-plan.csv`](cost-plan.csv) — `plan-only` pre-spend route budget

Run offline validation & cost estimation right after cloning:

```bash
python3 scripts/validate_plan.py \
  --block-manifest examples/live-action-90s/block-manifest.csv \
  --shot-plan examples/live-action-90s/shot-plan.csv \
  --timeline examples/live-action-90s/edit-timeline.csv \
  --cost examples/live-action-90s/cost-plan.csv

python3 scripts/estimate_cost.py examples/live-action-90s/cost-plan.csv
```
