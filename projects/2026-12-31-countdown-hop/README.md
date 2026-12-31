# Countdown Hop 🎆

Day 7 of [daily-lab](../../) — 2026-12-31.

Every city runs its own New Year's Eve countdown show at the same time, so
nobody can watch them all live. Countdown Hop takes the segments you care
about, each with a time window and a priority score, and computes the
non-overlapping set with the highest total priority — the best
livestream-hopping route for the night. It is classic weighted interval
scheduling, solved exactly with dynamic programming (no greedy guessing:
two medium segments can beat one big one, and the tool will find that).

Times may cross midnight: `23:55-00:10` and a `00:15` start are both
understood as belonging to the same night.

## Run

Python 3.9+, standard library only.

```bash
# Built-in demo night
python3 countdown_hop.py

# Your own segments: "<name> <HH:MM>-<HH:MM> <priority>"
python3 countdown_hop.py \
  "Taipei fireworks 23:55-00:10 10" \
  "Taichung finale 23:00-23:40 6" \
  "Tainan encore 00:15-01:00 5"
```

Output lists the chosen route in time order, its total priority, and which
segments were skipped because they overlapped a better pick. The demo
segments are illustrative, not an official schedule — plug in the real
lineup times for your own night.

## Test

```bash
python3 test_countdown_hop.py
```

Six self-checks cover priority trade-offs, midnight crossing, back-to-back
segments, clock formatting, and input validation.

## Inspiration & credits

Inspired by Taiwan's Dec 31, 2026 countdown coverage — simultaneous shows
in Taipei, New Taipei, Taoyuan, Taichung, Tainan, Kaohsiung, Taitung and
more, with roundups noting you cannot chase every livestream at once
(CNA and China Times New Year's Eve guides, 2026-12-30/31). The problem
framing is from that coverage; the code here is original.

This is an AI-assisted daily experiment, written with Muse (布丁) for the
daily-lab repository.
