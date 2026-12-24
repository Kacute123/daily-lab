# 🍮 Pudding Constellation

Day 1 of [daily-lab](../../) — 2026-12-25, Christmas Day.

Turn any piece of text into a deterministic ASCII star map. The same seed
always produces the same sky, and somewhere near the centre hides one special
pudding star.

## Run it

```bash
python3 constellation.py "merry christmas"
python3 constellation.py --width 72 --height 24 --stars 90 "pudding"
```

No dependencies; Python 3.9+ is enough.

## Test it

```bash
python3 test_constellation.py
```

## How it works

The seed text is hashed with SHA-256, and the digest seeds a pseudorandom
generator that places stars of different brightness on a grid. Because the
hash is stable, the sky is stable: share a seed, share a constellation.

Inspiration: generative ASCII art and seed-based procedural generation.
Code written for this repository as an AI-assisted daily experiment.
