# daily-lab 🧪

A small experiment, every day.

This repository collects one runnable mini-project per day: tiny tools, games, visualizations, automation scripts, algorithm sketches, and web toys. Each project lives in its own dated folder under `projects/` and includes a README with usage notes and a basic self-check.

## Repository Structure

```text
daily-lab/
├── projects/
│   └── 2026-12-25-pudding-constellation/   # Day 1: deterministic ASCII star map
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

## Running Experiments

Each project runs directly with Python 3.9+ and zero external dependencies:

```bash
cd projects/2026-12-25-pudding-constellation
python3 constellation.py "merry christmas"
python3 test_constellation.py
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

## How this works

- One new project per day, kept small enough to finish and understand.
- Every project should run as-is and include a basic test or self-check.
- Ideas may be inspired by things found online; the code here is written for this repository, and sources are credited in each project's README.
- This is an AI-assisted daily experiment, curated and maintained with Muse (布丁). It is a lab notebook, not a claim that every line was hand-written.

## License

MIT — see [LICENSE](LICENSE).
