#!/usr/bin/env python3
"""Pudding Constellation: turn seed text into a deterministic ASCII star map.

The same seed always produces the same sky, so you can share a seed with a
friend and both of you will see exactly the same constellation.

Usage:
    python3 constellation.py "merry christmas"
    python3 constellation.py --width 72 --height 24 --stars 90 "pudding"
"""

from __future__ import annotations

import argparse
import hashlib
import random

# Brighter glyphs are rarer, like real stars.
GLYPHS = [".", ".", ".", "·", "*", "*", "✦"]


def make_sky(seed: str, width: int = 64, height: int = 20, stars: int = 70) -> str:
    """Return an ASCII star map that is fully determined by ``seed``."""
    if width < 8 or height < 4:
        raise ValueError("width must be >= 8 and height must be >= 4")
    if stars < 0:
        raise ValueError("stars must be >= 0")

    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    rng = random.Random(int.from_bytes(digest[:8], "big"))

    grid = [[" "] * width for _ in range(height)]
    placed = 0
    attempts = 0
    max_attempts = stars * 50 + 100
    while placed < stars and attempts < max_attempts:
        attempts += 1
        x = rng.randrange(width)
        y = rng.randrange(height)
        if grid[y][x] != " ":
            continue
        grid[y][x] = rng.choice(GLYPHS)
        placed += 1

    # One special pudding star, placed deterministically near the centre.
    px = width // 2 + rng.randint(-width // 8, width // 8)
    py = height // 2 + rng.randint(-height // 8, height // 8)
    grid[py][px] = "🍮"

    border = "+" + "-" * width + "+"
    rows = ["|" + "".join(row) + "|" for row in grid]
    return "\n".join([border, *rows, border])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", nargs="?", default="pudding",
                        help="text that determines the sky (default: pudding)")
    parser.add_argument("--width", type=int, default=64)
    parser.add_argument("--height", type=int, default=20)
    parser.add_argument("--stars", type=int, default=70)
    args = parser.parse_args()

    print(make_sky(args.seed, args.width, args.height, args.stars))
    print(f'seed: "{args.seed}" — same seed, same sky ✨')


if __name__ == "__main__":
    main()
