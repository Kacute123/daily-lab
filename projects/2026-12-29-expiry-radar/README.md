# Expiry Radar

Day 5 of [daily-lab](../../) — 2026-12-29.

Year-end is when everything expires at once: loyalty points, coupons,
subscriptions, the milk at the back of the fridge. Expiry Radar takes a
list of `name:YYYY-MM-DD` items and sweeps them into three buckets —
already expired, due within your warning window, and safe for now —
soonest first, so nothing quietly lapses on December 31.

## Run

```sh
python3 expiry_radar.py "coffee points:2026-12-31" "milk:2026-12-30" "gym pass:2027-03-01"
```

Or pipe a list in (blank lines and `#` comments are ignored):

```sh
python3 expiry_radar.py --within 14 < items.txt
```

Options: `--today YYYY-MM-DD` sets the reference date (handy for
planning ahead), `--within N` sets the warning window in days
(default 7). No dependencies beyond the Python 3 standard library.

## Test

```sh
python3 test_expiry_radar.py
```

## Inspiration

Year-end "use it or lose it" reminders circulating on social feeds in
late December 2026 — points and coupons expiring on December 31 —
turned into a tiny deterministic tool. Code written for this
repository as an AI-assisted daily experiment, curated and maintained
with Muse (布丁).
