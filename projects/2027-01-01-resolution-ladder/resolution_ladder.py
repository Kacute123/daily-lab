#!/usr/bin/env python3
"""Resolution Ladder: turn a New Year's resolution into a dated plan.

A resolution like "walk more" is hard to keep because it has no dates.
This tool takes a start date, the weekdays you will act, a normal size
and a bad-day size, and produces:

* the first sessions on a calendar ladder,
* milestone dates (day 7 / 30 / 66 from the start),
* how many sessions and minutes that adds up to, and
* an analysis of a check-in log such as ``11101`` (1 = done, 0 = missed)
  using the "never miss twice" rule: one miss is weather, two in a row
  is the signal to shrink the habit, not to quit.

Standard library only. Python 3.9+.
"""

from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass
from datetime import date, timedelta

DAY_NAMES = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
MILESTONES = (7, 30, 66)


def parse_days(text: str) -> tuple[int, ...]:
    """Parse 'mon,wed,fri' or 'daily' into weekday numbers (Mon=0)."""
    text = text.strip().lower()
    if text in ("daily", "everyday", "all"):
        return tuple(range(7))
    days: list[int] = []
    for part in text.split(","):
        part = part.strip()[:3]
        if part not in DAY_NAMES:
            raise ValueError(
                f"unknown weekday {part!r}; use mon,tue,wed,thu,fri,sat,sun or daily"
            )
        days.append(DAY_NAMES.index(part))
    if not days:
        raise ValueError("at least one weekday is required")
    return tuple(sorted(set(days)))


def sessions_between(start: date, end: date, weekdays: tuple[int, ...]) -> list[date]:
    """All session dates from start to end inclusive on the given weekdays."""
    if end < start:
        return []
    out: list[date] = []
    current = start
    while current <= end:
        if current.weekday() in weekdays:
            out.append(current)
        current += timedelta(days=1)
    return out


def nth_session(start: date, weekdays: tuple[int, ...], n: int) -> date:
    """Date of the n-th session (1-based), counting from start inclusive."""
    if n < 1:
        raise ValueError("n must be at least 1")
    seen = 0
    current = start
    while True:
        if current.weekday() in weekdays:
            seen += 1
            if seen == n:
                return current
        current += timedelta(days=1)


@dataclass(frozen=True)
class LogReport:
    done: int
    missed: int
    adherence: float
    current_streak: int
    longest_streak: int
    double_misses: int
    verdict: str


def analyse_log(log: str) -> LogReport:
    """Analyse a check-in log of 1s (done) and 0s (missed), oldest first."""
    cleaned = log.strip()
    if not cleaned or any(ch not in "01" for ch in cleaned):
        raise ValueError("log must be a non-empty string of 1s and 0s, e.g. 11101")
    done = cleaned.count("1")
    missed = cleaned.count("0")
    longest = current = 0
    for ch in cleaned:
        current = current + 1 if ch == "1" else 0
        longest = max(longest, current)
    double_misses = cleaned.count("00")
    if cleaned.endswith("00"):
        verdict = "two misses in a row: shrink to the bad-day size today, do not restart"
    elif cleaned.endswith("0"):
        verdict = "one miss: normal weather, just make the next session"
    else:
        verdict = "on a streak: protect it with the bad-day size when needed"
    return LogReport(
        done=done,
        missed=missed,
        adherence=done / len(cleaned),
        current_streak=current,
        longest_streak=longest,
        double_misses=double_misses,
        verdict=verdict,
    )


def projected_finish(
    start: date, weekdays: tuple[int, ...], target: int, adherence: float
) -> date:
    """When the target-th *completed* session lands at the given adherence.

    With perfect adherence this is simply the target-th session. Below
    100% we need ceil(target / adherence) scheduled sessions. Adherence
    is floored at 0.1 so a rough start still yields a finite date.
    """
    if target < 1:
        raise ValueError("target must be at least 1")
    rate = min(1.0, max(0.1, adherence))
    scheduled_needed = math.ceil(target / rate)
    return nth_session(start, weekdays, scheduled_needed)


def render_ladder(start: date, weekdays: tuple[int, ...], weeks: int = 4) -> str:
    """A Mon-Sun grid for the first weeks; [x] marks a session day."""
    monday = start - timedelta(days=start.weekday())
    lines = ["      " + "  ".join(name.capitalize() for name in DAY_NAMES)]
    for week in range(weeks):
        cells = []
        for offset in range(7):
            day = monday + timedelta(days=week * 7 + offset)
            if day < start:
                cells.append("  . ")
            elif day.weekday() in weekdays:
                cells.append(f"[{day.day:2d}]")
            else:
                cells.append(f" {day.day:2d} ")
        lines.append(f"W{week + 1:<4}" + " ".join(cells))
    return "\n".join(lines)


def build_report(
    name: str,
    start: date,
    weekdays: tuple[int, ...],
    minutes: int,
    bad_day: int,
    target: int,
    log: str | None,
) -> str:
    if minutes <= 0 or bad_day <= 0:
        raise ValueError("minutes and bad-day minutes must be positive")
    if bad_day > minutes:
        raise ValueError("bad-day size should not exceed the normal size")
    day_label = (
        "every day"
        if len(weekdays) == 7
        else ", ".join(DAY_NAMES[d].capitalize() for d in weekdays)
    )
    lines = [
        f"Resolution Ladder: {name}",
        f"Start {start.isoformat()} ({DAY_NAMES[start.weekday()].capitalize()}), "
        f"{day_label}, {minutes} min (bad-day version: {bad_day} min)",
        "",
        render_ladder(start, weekdays),
        "",
        "Milestones:",
    ]
    for milestone in MILESTONES:
        day = start + timedelta(days=milestone - 1)
        count = len(sessions_between(start, day, weekdays))
        lines.append(
            f"  day {milestone:<3} {day.isoformat()}  "
            f"{count} sessions, {count * minutes} min "
            f"({count * bad_day} min if every day were a bad day)"
        )
    perfect = nth_session(start, weekdays, target)
    lines += [
        "",
        f"Target: {target} completed sessions -> {perfect.isoformat()} "
        "with perfect attendance.",
    ]
    if log:
        report = analyse_log(log)
        finish = projected_finish(start, weekdays, target, report.adherence)
        lines += [
            f"Log {log}: {report.done} done, {report.missed} missed, "
            f"adherence {report.adherence:.0%}, current streak "
            f"{report.current_streak}, longest {report.longest_streak}, "
            f"double misses {report.double_misses}.",
            f"Verdict: {report.verdict}.",
            f"At this adherence the target lands around {finish.isoformat()} "
            "instead -- later, not failed.",
        ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--name", default="Walk after dinner")
    parser.add_argument("--start", default="2027-01-01",
                        help="start date YYYY-MM-DD (default 2027-01-01)")
    parser.add_argument("--days", default="mon,wed,fri",
                        help="weekdays, e.g. mon,wed,fri or daily")
    parser.add_argument("--minutes", type=int, default=20)
    parser.add_argument("--bad-day", type=int, default=5,
                        help="the smaller version that still counts")
    parser.add_argument("--target", type=int, default=66,
                        help="completed sessions to aim for")
    parser.add_argument("--log", default=None,
                        help="check-in log of 1s and 0s, oldest first")
    args = parser.parse_args(argv)
    try:
        start = date.fromisoformat(args.start)
        weekdays = parse_days(args.days)
        print(build_report(args.name, start, weekdays, args.minutes,
                           args.bad_day, args.target, args.log))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
