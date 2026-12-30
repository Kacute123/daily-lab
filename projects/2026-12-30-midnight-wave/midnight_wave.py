#!/usr/bin/env python3
"""Midnight Wave — watch the New Year roll around the planet.

New Year does not arrive everywhere at once. Because UTC offsets run from
+14 down to -12, local midnight on 1 January sweeps across the Earth over
roughly 26 hours. This tool computes, for a curated list of cities, the
exact moment each one reaches midnight (using the IANA time zone database
via :mod:`zoneinfo`, so daylight saving is handled for you), sorts them
into arrival order, and shows the wave relative to your home time zone.

Examples:
    python3 midnight_wave.py                 # next New Year, home = Taipei
    python3 midnight_wave.py --year 2027 --home Europe/Paris
    python3 midnight_wave.py --now 2026-12-31T20:00:00+08:00
    python3 midnight_wave.py --json
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

# (display name, IANA zone). A spread across the offset range, including a
# few fractional offsets (+13:45, +05:45, +05:30) that make the wave
# more interesting than a neat one-city-per-hour staircase.
CITIES: list[tuple[str, str]] = [
    ("Kiritimati", "Pacific/Kiritimati"),
    ("Chatham Islands", "Pacific/Chatham"),
    ("Auckland", "Pacific/Auckland"),
    ("Sydney", "Australia/Sydney"),
    ("Tokyo", "Asia/Tokyo"),
    ("Taipei", "Asia/Taipei"),
    ("Bangkok", "Asia/Bangkok"),
    ("Kathmandu", "Asia/Kathmandu"),
    ("Delhi", "Asia/Kolkata"),
    ("Dubai", "Asia/Dubai"),
    ("Paris", "Europe/Paris"),
    ("London", "Europe/London"),
    ("São Paulo", "America/Sao_Paulo"),
    ("New York", "America/New_York"),
    ("Chicago", "America/Chicago"),
    ("Denver", "America/Denver"),
    ("Los Angeles", "America/Los_Angeles"),
    ("Honolulu", "Pacific/Honolulu"),
    ("Pago Pago", "Pacific/Pago_Pago"),
]


@dataclass(frozen=True)
class Arrival:
    city: str
    zone: str
    midnight_utc: datetime  # aware, in UTC

    def offset_label(self) -> str:
        local = self.midnight_utc.astimezone(ZoneInfo(self.zone))
        off = local.utcoffset() or timedelta(0)
        total_minutes = int(off.total_seconds() // 60)
        sign = "+" if total_minutes >= 0 else "-"
        total_minutes = abs(total_minutes)
        return f"UTC{sign}{total_minutes // 60:02d}:{total_minutes % 60:02d}"


def arrivals(year: int, cities: list[tuple[str, str]] | None = None) -> list[Arrival]:
    """Return each city's 1 Jan ``year`` local midnight, earliest first."""
    result = []
    for city, zone in cities or CITIES:
        local_midnight = datetime(year, 1, 1, tzinfo=ZoneInfo(zone))
        result.append(Arrival(city, zone, local_midnight.astimezone(timezone.utc)))
    result.sort(key=lambda a: (a.midnight_utc, a.city))
    return result


def wave_span(wave: list[Arrival]) -> timedelta:
    """Time between the first and last midnight in the list."""
    if len(wave) < 2:
        return timedelta(0)
    return wave[-1].midnight_utc - wave[0].midnight_utc


def next_new_year(now: datetime) -> int:
    """The year whose 1 January is still ahead of ``now`` (UTC-based)."""
    return now.year + 1 if now >= datetime(now.year, 1, 2, tzinfo=timezone.utc) else now.year


def format_delta(delta: timedelta) -> str:
    """Human-friendly signed duration, e.g. 'in 3h 05m' or '2h 10m ago'."""
    seconds = int(delta.total_seconds())
    past = seconds < 0
    seconds = abs(seconds)
    days, seconds = divmod(seconds, 86400)
    hours, seconds = divmod(seconds, 3600)
    minutes = seconds // 60
    parts = []
    if days:
        parts.append(f"{days}d")
    if hours or days:
        parts.append(f"{hours}h")
    parts.append(f"{minutes:02d}m")
    text = " ".join(parts)
    return f"{text} ago" if past else f"in {text}"


def progress_bar(fraction: float, width: int = 26) -> str:
    fraction = min(1.0, max(0.0, fraction))
    filled = round(fraction * width)
    return "█" * filled + "░" * (width - filled)


def render(wave: list[Arrival], home: str, now: datetime, year: int) -> str:
    home_zone = ZoneInfo(home)
    span = wave_span(wave)
    lines = [
        f"🌊 Midnight Wave — New Year {year} "
        f"rolls across {len(wave)} cities over {format_delta(span).removeprefix('in ')}",
        f"   Times shown in {home}; “wave” bar marks position in the sweep.",
        "",
    ]
    first = wave[0].midnight_utc if wave else now
    for a in wave:
        home_time = a.midnight_utc.astimezone(home_zone)
        frac = (a.midnight_utc - first) / span if span else 0.0
        marker = "🎆" if a.midnight_utc <= now else "  "
        lines.append(
            f"{marker} {a.city:<16} {a.offset_label()}  "
            f"{home_time:%m-%d %H:%M}  {format_delta(a.midnight_utc - now):>10}  "
            f"{progress_bar(frac)}"
        )
    done = sum(1 for a in wave if a.midnight_utc <= now)
    lines += ["", f"{done}/{len(wave)} cities are already in the new year."]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--year", type=int, help="New Year to show (default: the next one)")
    parser.add_argument("--home", default="Asia/Taipei", help="IANA zone for displayed times")
    parser.add_argument("--now", help="ISO 8601 moment to compare against (default: now)")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of text")
    args = parser.parse_args(argv)

    try:
        ZoneInfo(args.home)
    except (ZoneInfoNotFoundError, ValueError):
        parser.error(f"unknown time zone: {args.home}")

    if args.now:
        try:
            now = datetime.fromisoformat(args.now)
        except ValueError:
            parser.error(f"--now must be ISO 8601, got: {args.now}")
        if now.tzinfo is None:
            now = now.replace(tzinfo=timezone.utc)
    else:
        now = datetime.now(timezone.utc)

    year = args.year or next_new_year(now)
    wave = arrivals(year)

    if args.json:
        home_zone = ZoneInfo(args.home)
        print(json.dumps({
            "year": year,
            "home": args.home,
            "span_hours": wave_span(wave).total_seconds() / 3600,
            "arrivals": [
                {
                    "city": a.city,
                    "zone": a.zone,
                    "offset": a.offset_label(),
                    "midnight_utc": a.midnight_utc.isoformat(),
                    "midnight_home": a.midnight_utc.astimezone(home_zone).isoformat(),
                }
                for a in wave
            ],
        }, indent=2, ensure_ascii=False))
    else:
        print(render(wave, args.home, now, year))
    return 0


if __name__ == "__main__":
    sys.exit(main())
