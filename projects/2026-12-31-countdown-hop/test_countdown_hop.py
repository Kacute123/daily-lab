#!/usr/bin/env python3
"""Self-checks for countdown_hop. Run: python3 test_countdown_hop.py"""

from countdown_hop import best_route, format_clock, parse_segment, render


def route_names(texts):
    route, total = best_route([parse_segment(t) for t in texts])
    return [s.name for s in route], total


def test_picks_higher_priority_over_overlap():
    names, total = route_names(
        ["Big show 23:00-00:30 10", "Small A 23:00-23:30 4", "Small B 23:40-00:10 4"]
    )
    assert names == ["Big show"] and total == 10, (names, total)


def test_two_smalls_can_beat_one_big():
    names, total = route_names(
        ["Big show 23:00-00:30 7", "Small A 23:00-23:30 4", "Small B 23:40-00:10 4"]
    )
    assert names == ["Small A", "Small B"] and total == 8, (names, total)


def test_crossing_midnight_and_back_to_back():
    names, total = route_names(
        ["Countdown 23:55-00:10 10", "Encore 00:10-01:00 5", "Early 20:00-21:00 3"]
    )
    assert names == ["Early", "Countdown", "Encore"] and total == 18, (names, total)


def test_clock_formatting():
    seg = parse_segment("Late set 00:15-01:00 6")
    assert format_clock(seg.start) == "00:15 (+1d)"
    assert seg.duration == 45


def test_bad_input_rejected():
    for bad in ["No window here", "Show 25:00-26:00 5", "Show 20:00-21:00 0",
                "Show 20:00-21:00 lots"]:
        try:
            parse_segment(bad)
        except ValueError:
            continue
        raise AssertionError(f"should have rejected: {bad!r}")


def test_render_mentions_total_and_skipped():
    out = render([parse_segment("A 23:00-00:00 9"), parse_segment("B 23:30-00:30 1")])
    assert "Total priority: 9" in out and "Skipped" in out and "B" in out


if __name__ == "__main__":
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for test in tests:
        test()
        print(f"ok {test.__name__}")
    print(f"{len(tests)} tests passed")
