# 🎁 Gift Exchange Shuffle

Day 3 of [daily-lab](../../) — 2026-12-27.

Draw who gives a gift to whom for a Christmas / year-end exchange, with a
guarantee that nobody draws themselves. The same seed always produces the
same draw, so the organiser can re-run it to verify the result, and specific
pairs can be forbidden (for example, partners who already exchange at home).

## Run it

```bash
python3 gift_exchange.py Alice Bob Carol Dave
python3 gift_exchange.py --seed party-2026 --forbid Alice:Bob Alice Bob Carol
```

No dependencies; Python 3.9+ is enough.

## Test it

```bash
python3 test_gift_exchange.py
```

## How it works

Receivers are shuffled with a pseudorandom generator seeded from the SHA-256
hash of the seed text, and the shuffle is retried until it is a derangement
(no fixed points) that also avoids every forbidden pair. Because the seed is
stable, the draw is stable: share a seed, share a draw.

Inspiration: Christmas gift-exchange posts were the most-liked topic on the
public Threads feed on 2026-12-25 (a gift-exchange post with 8,215 likes),
spotted while browsing for daily-lab ideas. This project was prepared ahead
of time and published as the 2026-12-27 experiment.
Code written for this repository as an AI-assisted daily experiment,
curated and maintained with Muse (布丁).
