# 🎆 Firework Countdown

Day 4 of [daily-lab](../../) — 2026-12-28.

A terminal New Year countdown with deterministic ASCII fireworks. The same
seed always launches the same show, frame by frame, so you can replay a
favourite volley or share a seed with a friend and watch identical skies.

## Run it

```bash
python3 fireworks.py
python3 fireworks.py --seed keelung-harbor --frames 12
python3 fireworks.py --now 2026-12-31T23:59:00 --frames 3
```

No dependencies; Python 3.9+ is enough.

## Test it

```bash
python3 test_fireworks.py
```

## How it works

Each volley is seeded from the SHA-256 hash of the seed text plus the volley
number. Particles fly outward from a burst centre, then droop under a simple
gravity term and fade from `*` to `.` as the frame ages; every six frames a
new volley launches. The countdown targets the next local Jan 1 at midnight
(or reports zero at the moment itself).

Inspiration: on 2026-12-28, Taiwanese news was full of New Year's Eve plans —
harbour fireworks and night markets in Keelung, countdown concerts from
Hualien to Taichung — with three days left until the 2027 countdown. This
project turns that anticipation into a tiny replayable show.
Code written for this repository as an AI-assisted daily experiment,
curated and maintained with Muse (布丁).
