# Example: The Cats Steal Back the Sun (90s standalone)

Fictional manifest example; no private media is included and no unreviewed clip is claimed as a finished film.

## Promise

Two apartment cats mistake a collapsed sun-shaped warming lamp for the real sun and build a ridiculous feline mechanism to raise it before their human wakes.

## Why it is pet-specific

- heat-seeking and sunbeam obsession;
- paw, bite-pull loop, body weight, tail balance, and cooperative pushing;
- cute seriousness versus tiny scale;
- final instinctive choice: after fixing the “sun,” both cats immediately occupy the same tiny warm spot.

## Block plan

| Block | Duration | Entry → beats → exit |
|---|---:|---|
| B01 Hook/problem | 25–30s | dark room → paw tests dead warm spot → cats trace cable → lamp shade drops safely → orange cat commits to repair |
| B02 Escalation | 25–30s | cable/stand visible → bite-pull loop and weight pedal fail → blue-eyed cat stabilizes base → mechanism begins moving |
| B03 Payoff | 25–30s | accepted moving state → cooperative final push → lamp rises and warms room → cats celebrate → both squeeze into one sun patch |

Each block must include exact contact points and a verified tail state. Text, timers, and phone UI are absent.

## Route examples

- Economy: long 720p I2V/R2V model with native ambience disabled or replaceable.
- Balanced: stronger multimodal model for the contact-heavy B02; cheaper long route for B01/B03.
- Hero insert: 5–8s macro paw/claw catching the fabric loop with a high-control short model.

Providers remain user-selectable.

## Runnable Production Pack (Offline Validation)

Bundled manifests in this directory:
- [`block-manifest.csv`](block-manifest.csv) — 3 photoreal 30s blocks (`B01`–`B03`, 90.0s total) with comedy & contact contracts
- [`shot-plan.csv`](shot-plan.csv) — 12 internal shots (`PET01`–`PET12`) with 6-field physics vectors & 6-field muted gag contracts
- [`edit-timeline.csv`](edit-timeline.csv) — gapless 90.0s 9:16 main video timeline

Validate offline right after cloning:

```bash
python3 scripts/validate_plan.py \
  --block-manifest examples/standalone-90s/block-manifest.csv \
  --shot-plan examples/standalone-90s/shot-plan.csv \
  --timeline examples/standalone-90s/edit-timeline.csv
```
