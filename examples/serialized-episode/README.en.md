# Example: Ten Minutes Before Closing — Serialized Episode Contract

A neighborhood service counter closes in ten minutes. Every episode forces one ordinary person to choose between an immediate practical loss and a relationship they have avoided. The same staff learn more about one another across the season.

## Serial constraints

- Each episode resolves one immediate choice.
- Season state tracks relationships, knowledge, promises, debts, injuries, props, and consequences.
- Staff may bring a visitor to the choice but cannot make it for them.
- Any recurring mystery or unusual rule needs setup, visible evidence, limit, and consequence.
- A cliffhanger advances one season question but never replaces the episode payoff.

## Episode manifest requirements

- local goal and payoff;
- season question advanced by one observable fact;
- relationship before/after state;
- recurring-rule setup → use → consequence;
- motivation and relationship contact before intervention;
- cold-viewer comprehension without previous-episode exposition dump.

## Runnable Production Pack (Offline Validation)

Bundled manifests in this directory:
- [`block-manifest.csv`](block-manifest.csv) — 4 blocks (`B01`–`B04`, 90.0s total) separating episode payoff from season cliffhanger
- [`shot-plan.csv`](shot-plan.csv) — 14 internal shots (`SE01`–`SE14`) with non-intervention blocking & post text plates (`TP_CLOCK_01`, `TP_DEBT_01`)
- [`edit-timeline.csv`](edit-timeline.csv) — gapless 90.0s 9:16 main video timeline
- [`story-memory.csv`](story-memory.csv) — cross-episode canon facts (`F01`–`F03`) tracking `valid_from/valid_to`, character knowledge, and `resume_cursor`

Validate offline right after cloning:

```bash
python3 scripts/validate_plan.py \
  --block-manifest examples/serialized-episode/block-manifest.csv \
  --shot-plan examples/serialized-episode/shot-plan.csv \
  --timeline examples/serialized-episode/edit-timeline.csv \
  --story-memory examples/serialized-episode/story-memory.csv
```
