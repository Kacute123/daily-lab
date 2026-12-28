# 🎁 Gift Exchange Shuffle

Day 3 of daily-lab — 2026-12-27.

Draw who gives a gift to whom for a Christmas / year-end exchange, with a guarantee that nobody draws themselves. The same seed and name list always produce the same draw, so the organiser can re-run it to verify the result, and specific pairs can be excluded.

## Run it

```bash
python3 gift_exchange.py Alice Bob Carol Dave
python3 gift_exchange.py --seed party-2026 --forbid Alice:Bob Alice Bob Carol
python3 gift_exchange.py --seed party-2026 --forbid-both Alice:Bob Alice Bob Carol Dave
```

No dependencies; Python 3.9+ is enough.

### Exclusions & reproducibility notes

- `--forbid GIVER:RECEIVER` is **one-way** (blocks `GIVER -> RECEIVER` only).
- `--forbid-both A:B` is **mutual** (blocks both `A -> B` and `B -> A`, e.g., partners who already exchange at home).
- Both flags can be repeated, and every referenced name must appear in the participant list (unknown names raise an error instead of being silently ignored).
- **Input order matters:** the same seed with names in a different order produces a different draw, so keep the participant list order consistent when re-running to verify.

## Test it

```bash
python3 test_gift_exchange.py
```

## How it works

Receivers are shuffled with a pseudorandom generator seeded from the SHA-256 hash of the seed text. A quick randomized pass handles typical draws while keeping existing seeds stable, and an exact backtracking fallback (most-constrained giver first) solves tightly constrained draws or immediately reports impossible constraints.

*Inspiration: Christmas gift-exchange posts were the most-liked topic on the public Threads feed on 2026-12-25 (a gift-exchange post with 8,215 likes), spotted while browsing for daily-lab ideas. This project was prepared ahead of time and published as the 2026-12-27 experiment. Code written for this repository as an AI-assisted daily experiment, curated and maintained with Muse (布丁).*
