#!/usr/bin/env python3
"""Countdown Hop: plan the best livestream-hopping route for New Year's Eve.

On Dec 31 every city runs its own countdown show at the same time, so you
cannot watch them all live. Give each show (or segment) a time window and a
priority score, and this tool picks the non-overlapping set with the highest
total score -- classic weighted interval scheduling, solved exactly with
dynamic programming. Times may cross midnight (e.g. 23:30-00:30).

Usage:
    python3 countdown_hop.py "Taipei fireworks 23:55-00:10 10" \
        "Taichung finale 23:00-23:40 6" "Tainan encore 00:15-01:00 5"

Each argument is "<name> <HH:MM>-<HH:MM> <priority>". With no arguments a
small built-in demo night is planned instead.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class Segment:
    name: str
    start: int  # minutes from 00:00 of Dec 31; may exceed 1440 past midnight
    end: int
    priority: int

    @property
    def duration(self) -> int:
        return self.end - self.start


def parse_clock(text: str, *, after_midnight: bool = False) -> int:
    """Parse 'HH:MM' into minutes; small hours roll into the next day."""
    hours, sep, minutes = text.partition(":")
    if not sep or not hours.isdigit() or not minutes.isdigit():
        raise ValueError(f"bad time: {text!r} (want HH:MM)")
    h, m = int(hours), int(minutes)
    if not (0 <= h <= 23 and 0 <= m <= 59):
        raise ValueError(f"time out of range: {text!r}")
    total = h * 60 + m
    if after_midnight and total < 12 * 60:
        total += 24 * 60
    return total


def format_clock(minutes: int) -> str:
    suffix = " (+1d)" if minutes >= 24 * 60 else ""
    minutes %= 24 * 60
    return f"{minutes // 60:02d}:{minutes % 60:02d}{suffix}"


def parse_segment(text: str) -> Segment:
    """Parse '<name> <HH:MM>-<HH:MM> <priority>' (name may contain spaces)."""
    parts = text.rsplit(None, 2)
    if len(parts) != 3:
        raise ValueError(f"bad segment: {text!r} (want 'name HH:MM-HH:MM priority')")
    name, window, priority_text = parts
    start_text, sep, end_text = window.partition("-")
    if not sep:
        raise ValueError(f"bad window: {window!r} (want HH:MM-HH:MM)")
    start = parse_clock(start_text, after_midnight=True)
    end = parse_clock(end_text, after_midnight=True)
    if end <= start:
        end += 24 * 60  # e.g. 23:30-00:30, or a show ending after midnight
    if end - start > 12 * 60:
        raise ValueError(f"segment longer than 12h looks like a typo: {text!r}")
    try:
        priority = int(priority_text)
    except ValueError:
        raise ValueError(f"priority must be an integer: {priority_text!r}") from None
    if priority <= 0:
        raise ValueError(f"priority must be positive: {text!r}")
    if not name.strip():
        raise ValueError(f"segment needs a name: {text!r}")
    return Segment(name.strip(), start, end, priority)


def best_route(segments: list[Segment]) -> tuple[list[Segment], int]:
    """Return the highest-priority non-overlapping subset, in time order.

    Weighted interval scheduling: sort by end time, then DP over
    "take it (plus best route ending before it starts) vs. skip it".
    Ties keep the earlier-finishing route, so results are deterministic.
    """
    ordered = sorted(segments, key=lambda s: (s.end, s.start, s.name))
    # best[i] = (total priority, route) using only ordered[:i]
    best: list[tuple[int, tuple[Segment, ...]]] = [(0, ())]
    for i, seg in enumerate(ordered):
        # Latest index j <= i whose segments all end by seg.start.
        j = i
        while j > 0 and ordered[j - 1].end > seg.start:
            j -= 1
        take_total = best[j][0] + seg.priority
        skip_total = best[i][0]
        if take_total > skip_total:
            best.append((take_total, best[j][1] + (seg,)))
        else:
            best.append(best[i])
    total, route = best[len(ordered)]
    return list(route), total


DEMO = [
    "New Taipei river fireworks 20:27-20:41 8",
    "Taoyuan opening set 19:00-20:00 5",
    "Taipei countdown + 101 fireworks 23:55-00:10 10",
    "Taichung headliner 23:00-23:45 7",
    "Taitung late set 00:15-01:00 6",
    "Kaohsiung finale 23:30-00:20 9",
]


def render(segments: list[Segment]) -> str:
    route, total = best_route(segments)
    lines = ["🎆 Countdown Hop — tonight's best route", ""]
    if not route:
        lines.append("Nothing to watch. Add some segments!")
        return "\n".join(lines)
    for seg in route:
        lines.append(
            f"  {format_clock(seg.start)}–{format_clock(seg.end)}  "
            f"{seg.name}  (priority {seg.priority}, {seg.duration} min)"
        )
    skipped = [s.name for s in segments if s not in route]
    lines.append("")
    lines.append(f"Total priority: {total} across {len(route)} stop(s).")
    if skipped:
        lines.append("Skipped (overlaps a better pick): " + ", ".join(skipped))
    return "\n".join(lines)


def main(argv: list[str]) -> int:
    texts = argv[1:] or DEMO
    try:
        segments = [parse_segment(t) for t in texts]
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(render(segments))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
