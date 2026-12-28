#!/usr/bin/env python3
"""Tests for gift_exchange.py. Run: python3 test_gift_exchange.py"""

from contextlib import redirect_stderr, redirect_stdout
import io
import time

from gift_exchange import draw, main

NAMES = ["Alice", "Bob", "Carol", "Dave", "Erin"]


def test_nobody_draws_themselves() -> None:
    for seed in ["a", "party-2026", "pudding", "聖誕快樂"]:
        result = draw(NAMES, seed=seed)
        assert set(result) == set(NAMES)
        assert set(result.values()) == set(NAMES)
        assert all(g != r for g, r in result.items())


def test_same_seed_same_draw() -> None:
    assert draw(NAMES, seed="x") == draw(NAMES, seed="x")


def test_forbidden_pair_is_respected_across_seeds() -> None:
    for seed in ["a", "b", "x", "party-2026", "聖誕快樂"]:
        result = draw(NAMES, seed=seed, forbidden={("Alice", "Bob")})
        assert result["Alice"] != "Bob"


def test_mutual_forbidden_pairs() -> None:
    forbidden = {("Alice", "Bob"), ("Bob", "Alice")}
    for seed in ["a", "b", "party-2026", "pudding"]:
        result = draw(NAMES, seed=seed, forbidden=forbidden)
        assert result["Alice"] != "Bob"
        assert result["Bob"] != "Alice"


def test_rejects_too_few_or_duplicate_names() -> None:
    for bad in [["Alice"], ["Alice", "Alice"]]:
        try:
            draw(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"expected ValueError for {bad}")


def test_rejects_unknown_names_in_forbidden() -> None:
    for bad_pair in {("Ghost", "Alice"), ("Alice", "Ghost")}:
        try:
            draw(NAMES, forbidden={bad_pair})
        except ValueError as exc:
            assert "unknown name" in str(exc)
        else:
            raise AssertionError(f"expected ValueError for {bad_pair}")


def test_impossible_constraints_fail_fast() -> None:
    start = time.monotonic()
    try:
        draw(["Alice", "Bob"], forbidden={("Alice", "Bob")})
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for impossible draw")
    elapsed = time.monotonic() - start
    assert elapsed < 0.5, f"expected fast failure, took {elapsed:.2f}s"


def test_tightly_constrained_draw_succeeds_via_backtracking() -> None:
    # Only one valid cycle: A->B->C->D->A
    allowed_next = {"Alice": "Bob", "Bob": "Carol", "Carol": "Dave", "Dave": "Alice"}
    names = list(allowed_next)
    forbidden = {
        (g, r) for g in names for r in names if g != r and allowed_next[g] != r
    }
    result = draw(names, seed="tight", forbidden=forbidden, attempts=5)
    assert result == allowed_next


def test_cli_forbid_and_forbid_both() -> None:
    stdout = io.StringIO()
    with redirect_stdout(stdout):
        main([
            "--seed", "cli-test",
            "--forbid", "Alice:Carol",
            "--forbid-both", "Alice:Bob",
            "Alice", "Bob", "Carol", "Dave",
        ])
    lines = stdout.getvalue().strip().splitlines()
    mapping = {}
    for line in lines[:-1]:
        giver, receiver = line.split(" -> ")
        mapping[giver] = receiver
    assert mapping["Alice"] != "Carol"
    assert mapping["Alice"] != "Bob"
    assert mapping["Bob"] != "Alice"


def test_cli_reports_value_error_cleanly() -> None:
    stderr = io.StringIO()
    try:
        with redirect_stderr(stderr):
            main(["--forbid", "Typo:Bob", "Alice", "Bob", "Carol"])
    except SystemExit as exc:
        assert exc.code == 2
    else:
        raise AssertionError("expected SystemExit(2) for unknown name")
    assert "unknown name" in stderr.getvalue()


if __name__ == "__main__":
    test_nobody_draws_themselves()
    test_same_seed_same_draw()
    test_forbidden_pair_is_respected_across_seeds()
    test_mutual_forbidden_pairs()
    test_rejects_too_few_or_duplicate_names()
    test_rejects_unknown_names_in_forbidden()
    test_impossible_constraints_fail_fast()
    test_tightly_constrained_draw_succeeds_via_backtracking()
    test_cli_forbid_and_forbid_both()
    test_cli_reports_value_error_cleanly()
    print("all tests passed 🎁")
