#!/usr/bin/env python3
"""Self-checks for Firework Countdown. Run: python3 test_fireworks.py"""

from datetime import datetime, timedelta

from fireworks import (format_countdown, next_new_year, render_frame,
                       time_until_new_year)


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def test_countdown_math():
    now = datetime(2026, 12, 28, 9, 50, 0)
    check(next_new_year(now) == datetime(2027, 1, 1),
          "Dec 28 should count down to the coming Jan 1")
    check(time_until_new_year(now) == timedelta(days=3, hours=14, minutes=10),
          "countdown delta should be exact")
    check(format_countdown(time_until_new_year(now)) == "3d 14:10:00",
          "countdown format should be Dd HH:MM:SS")
    check(next_new_year(datetime(2027, 1, 1)) == datetime(2027, 1, 1),
          "midnight on Jan 1 is the moment itself, not next year")
    check(time_until_new_year(datetime(2027, 1, 1)) == timedelta(0),
          "at midnight the countdown is zero")


def test_frame_is_deterministic():
    first = render_frame("keelung-harbor", frame=2)
    check(first == render_frame("keelung-harbor", frame=2),
          "same seed and frame must render the same sky")
    check(first != render_frame("keelung-harbor", frame=3),
          "the next frame should move the sparks")
    check(first != render_frame("another-seed", frame=2),
          "a different seed should launch a different show")


def test_frame_shape_and_sparks():
    lines = render_frame("daily-lab", frame=0, width=41, height=13).split("\n")
    check(len(lines) == 13, "frame should have the requested height")
    check(all(len(line) <= 41 for line in lines),
          "no line should exceed the requested width")
    art = "\n".join(lines)
    check("@" in art, "a fresh burst should show its core")
    check("#" in lines[-1], "the skyline should anchor the bottom row")


def test_invalid_input_is_rejected():
    for bad in (lambda: render_frame(width=5),
                lambda: render_frame(height=3),
                lambda: render_frame(frame=-1),
                lambda: format_countdown(timedelta(seconds=-1))):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError("invalid input should raise ValueError")


if __name__ == "__main__":
    test_countdown_math()
    test_frame_is_deterministic()
    test_frame_shape_and_sparks()
    test_invalid_input_is_rejected()
    print("All Firework Countdown checks passed. 🎆")
