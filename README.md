# daily-lab 🧪

A small experiment, every day.

This repository collects one runnable mini-project per day: tiny tools, games, visualizations, automation scripts, algorithm sketches, and web toys. Each project lives in its own dated folder under `projects/` and includes a README with usage notes and a basic self-check.

## Repository Structure

```text
daily-lab/
├── .github/
│   └── workflows/
│       └── test.yml                        # Runs scaffolder & project self-checks
├── projects/
│   ├── 2026-12-25-pudding-constellation/   # Day 1: deterministic ASCII star map
│   ├── 2026-12-26-braid-maze/              # Day 2: deterministic maze generator & BFS solver
│   ├── 2026-12-27-gift-exchange/           # Day 3: deterministic gift-exchange draw
│   ├── 2026-12-28-firework-countdown/     # Day 4: ASCII fireworks & New Year countdown
│   └── 2026-12-29-expiry-radar/          # Day 5: expiry sweep for points, coupons & leftovers
├── scripts/
│   ├── new_experiment.py                   # Zero-dependency scaffolder & lister
│   └── test_new_experiment.py              # Self-checks for the scaffolder
├── LICENSE
└── README.md
```

## Experiments Index

| Date | Project | Language / Deps | What it does |
| --- | --- | --- | --- |
| 2026-12-25 | [Pudding Constellation](projects/2026-12-25-pudding-constellation/) | Python 3.9+ (stdlib only) | Turns any seed text into a deterministic ASCII star map. |
| 2026-12-26 | [Braid Maze](projects/2026-12-26-braid-maze/) | Python 3.9+ (stdlib only) | Generates a deterministic ASCII maze with optional loops and BFS solver. |
| 2026-12-27 | [Gift Exchange Shuffle](projects/2026-12-27-gift-exchange/) | Python 3.9+ (stdlib only) | Draws a gift exchange where nobody draws themselves; same seed, same draw, forbidden pairs supported. |
| 2026-12-28 | [Firework Countdown](projects/2026-12-28-firework-countdown/) | Python 3.9+ (stdlib only) | Deterministic ASCII fireworks with a New Year countdown; same seed, same show. |
 2026-12-29 | [Expiry Radar](projects/2026-12-29-expiry-radar/) | Python 3.9+ (stdlib only) | Sweeps points, coupons and leftovers into expired / due-soon / safe buckets before they lapse. |
| 2026-12-30 | [Midnight Wave](projects/2026-12-30-midnight-wave/) | Python 3 · stdlib only | Watches local midnight sweep across 19 cities as the New Year rolls around the planet. |
| 2026-12-31 | [Countdown Hop](projects/2026-12-31-countdown-hop/) | Python 3.9+ (stdlib only) | Plans the best non-overlapping livestream-hopping route across simultaneous New Year's Eve countdown shows. | |
| 2027-01-01 | [Resolution Ladder](projects/2027-01-01-resolution-ladder/) | Python 3.9+ (stdlib only) | Turns a New Year's resolution into a dated weekday plan with bad-day fallback, day 7/30/66 milestones, and never-miss-twice check-in analysis. |
| 2027-01-02 | [Take Compare](projects/2027-01-02-take-compare/) | Python 3.10+ (stdlib only) | Ranks generated voice takes by silence, clipping, loudness and duration score. |


## Running Experiments

Each project runs directly with Python 3.9+ and zero external dependencies:

```bash
# Day 1: Pudding Constellation
cd projects/2026-12-25-pudding-constellation
python3 constellation.py "merry christmas"
python3 test_constellation.py

# Day 2: Braid Maze
cd ../2026-12-26-braid-maze
python3 maze.py --solve "daily-lab"
python3 test_maze.py

# Day 3: Gift Exchange Shuffle

cd ../2026-12-27-gift-exchange

python3 gift_exchange.py --seed party-2026 Alice Bob Carol Dave

python3 test_gift_exchange.py

# Day 4: Firework Countdown

cd ../2026-12-28-firework-countdown

python3 fireworks.py --seed keelung-harbor

python3 test_fireworks.py

# Day 5: Expiry Radar

cd ../2026-12-29-expiry-radar

python3 expiry_radar.py "coffee points:2026-12-31" "milk:2026-12-30"

python3 test_expiry_radar.py
```

## Adding a New Experiment

Use the included helper script to list existing experiments or scaffold a new dated folder with `README.md`, a starter script, and a self-check file:

```bash
# List existing experiments
python3 scripts/new_experiment.py --list

# Preview a new folder without writing files
python3 scripts/new_experiment.py ascii-clock --title "ASCII Clock" --dry-run

# Create projects/YYYY-MM-DD-ascii-clock/
python3 scripts/new_experiment.py ascii-clock --title "ASCII Clock"

# Run the scaffolder's own checks
python3 scripts/test_new_experiment.py
```
