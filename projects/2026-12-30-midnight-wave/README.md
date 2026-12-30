# Midnight Wave 🌊

New Year doesn't arrive everywhere at once. Because UTC offsets run from
+14 down to −12, local midnight on 1 January sweeps across the planet over
roughly 26 hours — a slow wave of fireworks. **Midnight Wave** computes
that sweep for 19 cities and shows when midnight reaches each one, in your
home time zone, with a little progress bar for where each city sits in
the wave.

Times come from the IANA time zone database (Python's `zoneinfo`), so
daylight saving and fractional offsets like Kathmandu's UTC+05:45 or the
Chatham Islands' UTC+13:45 are handled correctly instead of being
hard-coded.

## Run it

No dependencies — Python 3.9+ standard library only.

```bash
python3 midnight_wave.py                    # next New Year, times in Taipei
python3 midnight_wave.py --year 2027 --home Europe/Paris
python3 midnight_wave.py --now 2026-12-31T20:00:00+08:00   # pretend it's New Year's Eve
python3 midnight_wave.py --json             # machine-readable output
```

Sample (pretending it is 20:00 in Taipei on 31 Dec 2026):

```text
🌊 Midnight Wave — New Year 2027 rolls across 19 cities over 1d 1h 00m
   Times shown in Asia/Taipei; “wave” bar marks position in the sweep.

🎆 Kiritimati       UTC+14:00  12-31 18:00    2h 00m ago  ░░░░░░░░░░░░░░░░░░░░░░░░░░
🎆 Chatham Islands  UTC+13:45  12-31 18:15    1h 45m ago  ░░░░░░░░░░░░░░░░░░░░░░░░░░
🎆 Auckland         UTC+13:00  12-31 19:00    1h 00m ago  ░░░░░░░░░░░░░░░░░░░░░░░░░░
   Sydney           UTC+11:00  12-31 21:00   in 1h 00m  ███░░░░░░░░░░░░░░░░░░░░░░░
   Tokyo            UTC+09:00  12-31 23:00   in 3h 00m  █████░░░░░░░░░░░░░░░░░░░░░
   Taipei           UTC+08:00  01-01 00:00      in 4h 00m  ██████░░░░░░░░░░░░░░░░░░░░
   ...
   Pago Pago        UTC-11:00  01-01 19:00     in 23h 00m  ██████████████████████████

3/19 cities are already in the new year.
```

Cities that have already crossed into the new year get a 🎆.

## Test it

```bash
python3 -m unittest -v
```

The tests pin down known 2027 midnights (Taipei, London, the
Kathmandu/Delhi 15-minute gap), the 25-hour span of the curated city
list, offset labels, and the formatting helpers.

## Inspiration

Year-end countdown coverage in late December 2026 — social feeds full of
New Year's Eve line-ups and fireworks tests, plus explainers noting that
the New Year takes about 26 hours to circle the globe, starting in
Kiritimati (UTC+14) and ending near Baker Island (UTC−12). This tool
turns that fact into something you can run and poke at.

## About

Part of [daily-lab](../../): one small runnable project per day. This is
an AI-assisted daily experiment, curated and maintained with Muse (布丁);
the code was written for this repository.
