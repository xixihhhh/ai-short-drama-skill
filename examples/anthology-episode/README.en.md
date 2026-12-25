# Example: Night Shift Lost-and-Found — Unit Episode

The same night-shift staff solve one strange lost-item case per episode. Characters and workplace rules recur; every episode is self-contained and can change genre between warm, comic, and suspenseful.

## Episode contract

- Cold open: the lost object creates a visually strange consequence in the first three seconds.
- One employee follows policy; another follows a human clue. Their conflict complicates the search.
- The object changes meaning after a planted relationship or motive is revealed.
- Resolution changes one relationship and updates no more than one persistent season fact.
- A repeatable closing ritual ends the episode.

## Sample episode: The Umbrella That Never Got Wet

During a storm, an old umbrella arrives completely dry. Security footage or screen text is not used. Its bent ferrule, a dry bus ticket plate to be composited later, and two contradictory visitors plant the mystery. The apparent owner wants the umbrella destroyed; the finder wants it returned. The reveal reinterprets the dry fabric: it was carried inside a coat to protect a handmade drawing stored in its shaft. The staff's choice reunites the drawing with its intended recipient, then the workplace's leaking ceiling finally makes the umbrella wet.

The reveal must be supported by earlier visible handling, the umbrella's unusual weight, and the recipient's established habit. It may not introduce a new backstory in the final line.

## Runnable Production Pack (Offline Validation)

Bundled manifests in this directory:
- [`block-manifest.csv`](block-manifest.csv) — 4 30s blocks (`B01`–`B04`, 120.0s total) with prop/text-plate locks (`TP_TICKET_01`)
- [`shot-plan.csv`](shot-plan.csv) — 15 internal shots (`AN01`–`AN15`) covering multi-speaker binding, physical contact, and closing ritual
- [`edit-timeline.csv`](edit-timeline.csv) — gapless 120.0s 9:16 main video timeline

Validate offline right after cloning:

```bash
python3 scripts/validate_plan.py \
  --block-manifest examples/anthology-episode/block-manifest.csv \
  --shot-plan examples/anthology-episode/shot-plan.csv \
  --timeline examples/anthology-episode/edit-timeline.csv
```
