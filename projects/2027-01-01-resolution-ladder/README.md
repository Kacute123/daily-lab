# Resolution Ladder 🪜

Day 8 of [daily-lab](../../) — 2027-01-01.

New Year's resolutions usually die as vague intentions: "walk more" has
no dates, so no single day ever feels like the day you broke it.
Resolution Ladder turns one resolution into a dated plan — which
weekdays, how many minutes, and a smaller bad-day version that still
counts — then prints a four-week calendar ladder, the day 7 / 30 / 66
milestone dates with session and minute totals, and the date your
target session count lands on.

It also reads a check-in log (`11101`, 1 = done, 0 = missed) and
applies the "never miss twice" rule: one miss is weather, two in a row
means shrink to the bad-day size instead of restarting. At your current
adherence it projects a realistic finish date — later, not failed.

## Run

Python 3.9+, standard library only.

```bash
# Demo: walk after dinner, Mon/Wed/Fri from 2027-01-01
python3 resolution_ladder.py

# Your own resolution, with a check-in log so far
python3 resolution_ladder.py --name "Read 10 pages" --days daily \
  --minutes 15 --bad-day 2 --target 66 --log 11101
```

Options: `--start YYYY-MM-DD`, `--days mon,wed,fri` (or `daily`),
`--minutes`, `--bad-day`, `--target` completed sessions, `--log`.

## Test

```bash
python3 test_resolution_ladder.py
```

Five self-checks cover weekday parsing, session scheduling (including
day 66 of a daily habit starting 2027-01-01 landing on 2027-03-07),
log analysis and the never-miss-twice verdicts, finish-date projection
at partial adherence, and report rendering.

## Inspiration & credits

Inspired by the New Year's Day 2027 wave of resolution advice — small
daily actions, a bad-day fallback, tracking every day, and planning for
the first missed day instead of quitting (2027 resolution guides found
via web search on 2027-01-01, e.g. HabitLuma's and Goalfold's, which
also note the often-cited ~66-day median for a habit to feel
automatic). The plan framing is from that coverage; the code here is
original.

This is an AI-assisted daily experiment, written with Muse (布丁) for the
daily-lab repository.
