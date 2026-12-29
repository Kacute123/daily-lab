#!/usr/bin/env python3
"""Expiry Radar: sort things by how soon they expire.

Year-end is when points, coupons, subscriptions and leftovers all
expire at once. Feed this tool a list of ``name:YYYY-MM-DD`` items
and it prints a radar sweep: already expired first, then everything
due within your warning window, then the safe stuff.

Usage:
    python3 expiry_radar.py "coffee points:2026-12-31" "milk:2026-12-30"
    python3 expiry_radar.py --today 2026-12-29 --within 7 < items.txt

Input lines (arguments or stdin) look like ``name:YYYY-MM-DD``.
Blank lines and lines starting with ``#`` are ignored.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Item:
    name: str
    expires: date

    def days_left(self, today: date) -> int:
        return (self.expires - today).days


def parse_item(text: str) -> Item:
    name, sep, when = text.rpartition(":")
    if not sep or not name.strip():
        raise ValueError(f"expected 'name:YYYY-MM-DD', got {text!r}")
    return Item(name.strip(), date.fromisoformat(when.strip()))


def parse_items(lines) -> list[Item]:
    items = []
    for line in lines:
        line = line.strip()
        if line and not line.startswith("#"):
            items.append(parse_item(line))
    return items


def sweep(items: list[Item], today: date, within: int) -> dict[str, list[Item]]:
    """Bucket items into expired / due soon / safe, soonest first."""
    ordered = sorted(items, key=lambda i: (i.expires, i.name.lower()))
    return {
        "expired": [i for i in ordered if i.days_left(today) < 0],
        "due_soon": [i for i in ordered if 0 <= i.days_left(today) <= within],
        "safe": [i for i in ordered if i.days_left(today) > within],
    }


def _label(item: Item, today: date) -> str:
    days = item.days_left(today)
    if days < 0:
        when = f"expired {-days} day(s) ago"
    elif days == 0:
        when = "expires TODAY"
    elif days == 1:
        when = "expires tomorrow"
    else:
        when = f"{days} days left"
    return f"  {item.expires.isoformat()}  {item.name} ({when})"


def render(items: list[Item], today: date, within: int) -> str:
    buckets = sweep(items, today, within)
    lines = [f"Expiry Radar - {today.isoformat()} (warning window: {within} days)"]
    for title, key in (("EXPIRED", "expired"),
                       (f"DUE WITHIN {within} DAYS", "due_soon"),
                       ("SAFE FOR NOW", "safe")):
        lines.append(f"\n{title} ({len(buckets[key])})")
        if buckets[key]:
            lines.extend(_label(i, today) for i in buckets[key])
        else:
            lines.append("  -")
    return "\n".join(lines)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("items", nargs="*", help="'name:YYYY-MM-DD' items")
    parser.add_argument("--today", type=date.fromisoformat, default=date.today(),
                        help="reference date YYYY-MM-DD (default: today)")
    parser.add_argument("--within", type=int, default=7,
                        help="warning window in days (default: 7)")
    args = parser.parse_args(argv)
    if args.within < 0:
        parser.error("--within must be >= 0")
    try:
        items = parse_items(args.items or sys.stdin)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(render(items, args.today, args.within))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
