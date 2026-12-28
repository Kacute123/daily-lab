#!/usr/bin/env python3
"""Firework Countdown: deterministic ASCII fireworks plus a New Year timer.

The same seed and frame number always render the same sky, so a show can be
replayed or shared exactly. No dependencies; Python 3.9+ is enough.
"""

from __future__ import annotations

import argparse
import hashlib
import math
import random
from datetime import datetime, timedelta

SPARKS = "*+x·."


def _rng_for(seed: str, frame: int) -> random.Random:
    digest = hashlib.sha256(f"{seed}:{frame}".encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def next_new_year(now: datetime) -> datetime:
    """Return the next Jan 1 00:00 at or after ``now`` (naive local time)."""
    this_year = datetime(now.year, 1, 1)
    if now <= this_year:
        return this_year
    return datetime(now.year + 1, 1, 1)


def time_until_new_year(now: datetime) -> timedelta:
    return next_new_year(now) - now


def format_countdown(delta: timedelta) -> str:
    """Format a non-negative timedelta as ``Dd HH:MM:SS``."""
    if delta.total_seconds() < 0:
        raise ValueError("countdown cannot be negative")
    total = int(delta.total_seconds())
    days, rem = divmod(total, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, seconds = divmod(rem, 60)
    return f"{days}d {hours:02d}:{minutes:02d}:{seconds:02d}"


def render_frame(seed: str = "daily-lab", frame: int = 0,
                 width: int = 61, height: int = 21) -> str:
    """Render one deterministic ASCII firework frame.

    Each frame launches a few bursts; particles fly outward, slow down,
    and fall under gravity as the frame number grows, so consecutive
    frames read as an animation when printed in sequence.
    """
    if width < 15 or height < 7:
        raise ValueError("frame must be at least 15x7")
    if frame < 0:
        raise ValueError("frame cannot be negative")

    grid = [[" "] * width for _ in range(height)]
    rng = _rng_for(seed, frame // 6)  # a new volley every six frames
    age = frame % 6  # 0 = just burst, 5 = fading embers

    for _ in range(3):
        cx = rng.randrange(width // 6, width - width // 6)
        cy = rng.randrange(2, max(3, height // 2))
        particles = rng.randrange(14, 24)
        speed = rng.uniform(1.6, 2.6)
        for i in range(particles):
            angle = (2 * math.pi * i / particles) + rng.uniform(-0.08, 0.08)
            reach = speed * (age + 1) * rng.uniform(0.75, 1.1)
            x = int(round(cx + math.cos(angle) * reach * 1.9))
            y = int(round(cy + math.sin(angle) * reach * 0.55
                          + 0.16 * age * age))  # gravity droop
            if 0 <= x < width and 0 <= y < height:
                grid[y][x] = SPARKS[min(age, len(SPARKS) - 1)]
        if age == 0 and 0 <= cx < width and 0 <= cy < height:
            grid[cy][cx] = "@"

    # A little skyline so the fireworks have somewhere to launch from.
    skyline = rng.randrange(0, 2)
    for x in range(width):
        if (x // 7 + skyline) % 2 == 0:
            grid[height - 1][x] = "#"
            if x % 7 in (2, 4):
                grid[height - 2][x] = "#"
    return "\n".join("".join(row).rstrip() for row in grid)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", default="daily-lab",
                        help="seed text; same seed, same show")
    parser.add_argument("--frames", type=int, default=6,
                        help="how many frames to print (default: 6)")
    parser.add_argument("--width", type=int, default=61)
    parser.add_argument("--height", type=int, default=21)
    parser.add_argument("--now", default=None,
                        help="ISO datetime for the countdown, e.g. "
                             "2026-12-28T09:50:00 (default: local now)")
    args = parser.parse_args()
    if args.frames < 1:
        parser.error("--frames must be at least 1")

    now = datetime.fromisoformat(args.now) if args.now else datetime.now()
    target = next_new_year(now)
    print(f"🎆 {target.year} New Year countdown: "
          f"{format_countdown(target - now)} to go")
    for frame in range(args.frames):
        print()
        print(render_frame(args.seed, frame, args.width, args.height))


if __name__ == "__main__":
    main()
