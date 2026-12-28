#!/usr/bin/env python3
"""Gift Exchange Shuffle: nobody draws themselves.

Draw who gives a gift to whom for a Christmas / year-end exchange.
The same seed always produces the same draw, so the organiser can
re-run it to verify, and specific pairs can be forbidden
(one-way with --forbid, or mutual with --forbid-both).

Usage:
    python3 gift_exchange.py Alice Bob Carol Dave
    python3 gift_exchange.py --seed party-2026 --forbid Alice:Bob Alice Bob Carol
    python3 gift_exchange.py --seed party-2026 --forbid-both Alice:Bob Alice Bob Carol Dave
"""

from __future__ import annotations

import argparse
import hashlib
import random


def _backtrack_draw(
    names: list[str],
    allowed: dict[str, list[str]],
    rng: random.Random,
) -> dict[str, str] | None:
    """Find a valid derangement avoiding forbidden pairs via MRV backtracking."""
    options = {g: allowed[g][:] for g in names}
    for g in names:
        rng.shuffle(options[g])

    assigned: dict[str, str] = {}
    used_receivers: set[str] = set()

    def search() -> bool:
        if len(assigned) == len(names):
            return True
        # Pick the unassigned giver with the fewest remaining valid receivers.
        giver = min(
            (g for g in names if g not in assigned),
            key=lambda g: sum(1 for r in options[g] if r not in used_receivers),
        )
        for receiver in options[giver]:
            if receiver in used_receivers:
                continue
            assigned[giver] = receiver
            used_receivers.add(receiver)
            if search():
                return True
            del assigned[giver]
            used_receivers.remove(receiver)
        return False

    return assigned if search() else None


def draw(names: list[str], seed: str = "pudding",
         forbidden: set[tuple[str, str]] | None = None,
         attempts: int = 10_000) -> dict[str, str]:
    """Return {giver: receiver} where nobody gives to themselves.

    Deterministic for a given seed and name list order. Raises ValueError
    for fewer than two distinct names, unknown names in ``forbidden``, or
    if no valid draw exists.
    """
    forbidden = forbidden or set()
    if len(names) < 2:
        raise ValueError("need at least two people")
    name_set = set(names)
    if len(name_set) != len(names):
        raise ValueError("names must be distinct")

    for giver, receiver in sorted(forbidden):
        if giver not in name_set or receiver not in name_set:
            raise ValueError(f"unknown name in forbidden pair: {giver}:{receiver}")

    allowed = {
        g: [r for r in names if r != g and (g, r) not in forbidden]
        for g in names
    }
    possible_receivers = {r for choices in allowed.values() for r in choices}
    if any(not allowed[g] for g in names) or possible_receivers != name_set:
        raise ValueError("no valid draw found; try fewer forbidden pairs")

    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    rng = random.Random(int.from_bytes(digest[:8], "big"))

    # Fast path preserves existing seed outputs for lightly constrained draws.
    for _ in range(min(attempts, 200)):
        receivers = names[:]
        rng.shuffle(receivers)
        if any(g == r for g, r in zip(names, receivers)):
            continue
        if any((g, r) in forbidden for g, r in zip(names, receivers)):
            continue
        return dict(zip(names, receivers))

    # Exact fallback handles tightly constrained or provably impossible cases.
    result = _backtrack_draw(names, allowed, rng)
    if result is not None:
        return result
    raise ValueError("no valid draw found; try fewer forbidden pairs")


def _parse_pair(pair: str, flag: str, parser: argparse.ArgumentParser) -> tuple[str, str]:
    giver, sep, receiver = pair.partition(":")
    if not sep or not giver or not receiver:
        parser.error(f"{flag} expects GIVER:RECEIVER, got {pair!r}")
    return giver, receiver


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="+", help="participants")
    parser.add_argument("--seed", default="pudding",
                        help="same seed, same draw (default: pudding)")
    parser.add_argument("--forbid", action="append", default=[],
                        metavar="GIVER:RECEIVER",
                        help="one-way pair that must not happen; repeatable")
    parser.add_argument("--forbid-both", action="append", default=[],
                        metavar="A:B",
                        help="mutual pair that must not draw each other; repeatable")
    args = parser.parse_args(argv)

    forbidden: set[tuple[str, str]] = set()
    for pair in args.forbid:
        forbidden.add(_parse_pair(pair, "--forbid", parser))
    for pair in args.forbid_both:
        a, b = _parse_pair(pair, "--forbid-both", parser)
        forbidden.add((a, b))
        forbidden.add((b, a))

    try:
        result = draw(args.names, seed=args.seed, forbidden=forbidden)
    except ValueError as exc:
        parser.error(str(exc))

    for giver in args.names:
        print(f"{giver} -> {result[giver]}")
    print(f'seed: "{args.seed}" — same seed, same draw 🎁')


if __name__ == "__main__":
    main()
