#!/usr/bin/env python3
"""Gift Exchange Shuffle: nobody draws themselves.

Draw who gives a gift to whom for a Christmas / year-end exchange.
The same seed always produces the same draw, so the organiser can
re-run it to verify, and specific pairs can be forbidden
(for example, partners who already exchange gifts at home).

Usage:
    python3 gift_exchange.py Alice Bob Carol Dave
    python3 gift_exchange.py --seed party-2026 --forbid Alice:Bob Alice Bob Carol
"""

from __future__ import annotations

import argparse
import hashlib
import random


def draw(names: list[str], seed: str = "pudding",
         forbidden: set[tuple[str, str]] | None = None,
         attempts: int = 10_000) -> dict[str, str]:
    """Return {giver: receiver} where nobody gives to themselves.

    Deterministic for a given seed and name list. Raises ValueError
    for fewer than two distinct names, or if no valid draw is found.
    """
    forbidden = forbidden or set()
    if len(names) < 2:
        raise ValueError("need at least two people")
    if len(set(names)) != len(names):
        raise ValueError("names must be distinct")

    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    rng = random.Random(int.from_bytes(digest[:8], "big"))

    for _ in range(attempts):
        receivers = names[:]
        rng.shuffle(receivers)
        if any(g == r for g, r in zip(names, receivers)):
            continue
        if any((g, r) in forbidden for g, r in zip(names, receivers)):
            continue
        return dict(zip(names, receivers))
    raise ValueError("no valid draw found; try fewer forbidden pairs")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="+", help="participants")
    parser.add_argument("--seed", default="pudding",
                        help="same seed, same draw (default: pudding)")
    parser.add_argument("--forbid", action="append", default=[],
                        metavar="GIVER:RECEIVER",
                        help="pair that must not happen; repeatable")
    args = parser.parse_args()

    forbidden = set()
    for pair in args.forbid:
        giver, sep, receiver = pair.partition(":")
        if not sep or not giver or not receiver:
            parser.error(f"--forbid expects GIVER:RECEIVER, got {pair!r}")
        forbidden.add((giver, receiver))

    result = draw(args.names, seed=args.seed, forbidden=forbidden)
    for giver in args.names:
        print(f"{giver} -> {result[giver]}")
    print(f'seed: "{args.seed}" — same seed, same draw 🎁')


if __name__ == "__main__":
    main()
