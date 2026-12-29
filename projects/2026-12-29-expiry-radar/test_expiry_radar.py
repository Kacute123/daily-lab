#!/usr/bin/env python3
"""Tests for expiry_radar. Run: python3 test_expiry_radar.py"""

from datetime import date

from expiry_radar import parse_item, parse_items, render, sweep

TODAY = date(2026, 12, 29)


def test_parse():
    item = parse_item("coffee points:2026-12-31")
    assert item.name == "coffee points"
    assert item.expires == date(2026, 12, 31)
    assert item.days_left(TODAY) == 2
    # Names may contain colons; only the last one splits the date.
    assert parse_item("gym: annual pass:2027-01-15").name == "gym: annual pass"
    for bad in ("no date here", ":2026-12-31", "x:not-a-date"):
        try:
            parse_item(bad)
        except ValueError:
            pass
        else:
            raise AssertionError(f"expected ValueError for {bad!r}")


def test_parse_items_skips_blanks_and_comments():
    items = parse_items(["", "# note", "milk:2026-12-30", "  "])
    assert [i.name for i in items] == ["milk"]


def test_sweep_buckets_and_order():
    items = parse_items([
        "safe:2027-03-01", "soon-b:2027-01-02", "gone:2026-12-20",
        "today:2026-12-29", "soon-a:2027-01-02", "edge:2027-01-05",
    ])
    buckets = sweep(items, TODAY, within=7)
    assert [i.name for i in buckets["expired"]] == ["gone"]
    # Soonest first; same-day ties broken by name; window edge included.
    assert [i.name for i in buckets["due_soon"]] == ["today", "soon-a", "soon-b", "edge"]
    assert [i.name for i in buckets["safe"]] == ["safe"]


def test_render():
    out = render(parse_items(["milk:2026-12-29", "old:2026-12-28"]), TODAY, 7)
    assert "expires TODAY" in out
    assert "expired 1 day(s) ago" in out
    assert "SAFE FOR NOW (0)" in out


if __name__ == "__main__":
    test_parse()
    test_parse_items_skips_blanks_and_comments()
    test_sweep_buckets_and_order()
    test_render()
    print("all tests passed")
