#!/usr/bin/env python3
"""Self-checks for resolution_ladder. Run: python3 test_resolution_ladder.py"""

from datetime import date

from resolution_ladder import (
    analyse_log,
    build_report,
    nth_session,
    parse_days,
    projected_finish,
    render_ladder,
    sessions_between,
)

START = date(2027, 1, 1)  # a Friday


def check_parse_days() -> None:
    assert parse_days("mon,wed,fri") == (0, 2, 4)
    assert parse_days("daily") == tuple(range(7))
    assert parse_days("fri, mon, fri") == (0, 4)  # sorted, de-duplicated
    try:
        parse_days("funday")
    except ValueError:
        pass
    else:
        raise AssertionError("bad weekday should raise")


def check_sessions() -> None:
    mwf = parse_days("mon,wed,fri")
    # Fri Jan 1, then Mon 4, Wed 6, Fri 8.
    assert sessions_between(START, date(2027, 1, 8), mwf) == [
        date(2027, 1, 1), date(2027, 1, 4), date(2027, 1, 6), date(2027, 1, 8),
    ]
    assert nth_session(START, mwf, 1) == START
    assert nth_session(START, mwf, 4) == date(2027, 1, 8)
    # Daily from Jan 1: the 66th session is Mar 7, 2027.
    assert nth_session(START, parse_days("daily"), 66) == date(2027, 3, 7)


def check_log() -> None:
    report = analyse_log("11101")
    assert (report.done, report.missed) == (4, 1)
    assert report.adherence == 0.8
    assert report.current_streak == 1 and report.longest_streak == 3
    assert report.double_misses == 0
    assert "streak" in report.verdict
    assert "one miss" in analyse_log("110").verdict
    assert "shrink" in analyse_log("1100").verdict
    try:
        analyse_log("11x01")
    except ValueError:
        pass
    else:
        raise AssertionError("bad log should raise")


def check_projection() -> None:
    mwf = parse_days("mon,wed,fri")
    assert projected_finish(START, mwf, 4, 1.0) == date(2027, 1, 8)
    # At 50% adherence, 4 completions need 8 scheduled sessions.
    assert projected_finish(START, mwf, 4, 0.5) == nth_session(START, mwf, 8)
    # Adherence is floored, so even 0% still returns a finite date.
    assert projected_finish(START, mwf, 4, 0.0) == nth_session(START, mwf, 40)


def check_report_and_ladder() -> None:
    text = build_report("Read 10 pages", START, parse_days("daily"),
                        minutes=15, bad_day=2, target=66, log="11101")
    assert "day 66" in text and "2027-03-07" in text
    assert "adherence 80%" in text
    ladder = render_ladder(START, parse_days("mon,wed,fri"))
    assert "[ 1]" in ladder  # Friday Jan 1 is a session
    assert "  . " in ladder  # days before the start are blanked
    try:
        build_report("x", START, parse_days("daily"), 5, 10, 66, None)
    except ValueError:
        pass
    else:
        raise AssertionError("bad-day larger than normal should raise")


if __name__ == "__main__":
    check_parse_days()
    check_sessions()
    check_log()
    check_projection()
    check_report_and_ladder()
    print("all 5 checks passed")
