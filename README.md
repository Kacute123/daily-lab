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
│   └── 2026-12-26-braid-maze/              # Day 2: deterministic maze generator & BFS solver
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

## Automated Checks

Every push and pull request to `main` triggers the GitHub Actions workflow [`.github/workflows/test.yml`](.github/workflows/test.yml), which runs `scripts/test_new_experiment.py` and all `projects/*/test_*.py` self-checks on Python 3.12.

## How this works

- One new project per day, kept small enough to finish and understand.
- Every project should run as-is and include a basic test or self-check.
- Ideas may be inspired by things found online; the code here is written for this repository, and sources are credited in each project's README.
- This is an AI-assisted daily experiment, curated and maintained with Muse (布丁). It is a lab notebook, not a claim that every line was hand-written.

## License

MIT — see [LICENSE](LICENSE).
