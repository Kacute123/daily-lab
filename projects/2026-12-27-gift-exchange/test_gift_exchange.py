#!/usr/bin/env python3
"""Basic tests for gift_exchange.draw. Run: python3 test_gift_exchange.py"""

from gift_exchange import draw

NAMES = ["Alice", "Bob", "Carol", "Dave", "Erin"]


def test_nobody_draws_themselves():
    for seed in ["a", "party-2026", "pudding", "聖誕快樂"]:
        result = draw(NAMES, seed=seed)
        assert set(result) == set(NAMES)
        assert set(result.values()) == set(NAMES)
        assert all(g != r for g, r in result.items())


def test_same_seed_same_draw():
    assert draw(NAMES, seed="x") == draw(NAMES, seed="x")


def test_forbidden_pair_is_respected():
    result = draw(NAMES, seed="x", forbidden={("Alice", "Bob")})
    assert result["Alice"] != "Bob"


def test_rejects_too_few_or_duplicate_names():
    for bad in [["Alice"], ["Alice", "Alice"]]:
        try:
            draw(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"expected ValueError for {bad}")


if __name__ == "__main__":
    test_nobody_draws_themselves()
    test_same_seed_same_draw()
    test_forbidden_pair_is_respected()
    test_rejects_too_few_or_duplicate_names()
    print("all tests passed 🎁")
