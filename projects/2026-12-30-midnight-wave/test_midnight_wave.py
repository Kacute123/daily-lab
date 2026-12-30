"""Tests for midnight_wave. Run: python3 -m unittest -v"""

import unittest
from datetime import datetime, timedelta, timezone

from midnight_wave import (
    arrivals,
    format_delta,
    next_new_year,
    progress_bar,
    wave_span,
)


class TestArrivals(unittest.TestCase):
    def setUp(self):
        self.wave = arrivals(2027)

    def test_sorted_earliest_first(self):
        times = [a.midnight_utc for a in self.wave]
        self.assertEqual(times, sorted(times))

    def test_first_and_last(self):
        # Kiritimati (UTC+14) is first; Pago Pago (UTC-11) is last here.
        self.assertEqual(self.wave[0].city, "Kiritimati")
        self.assertEqual(self.wave[-1].city, "Pago Pago")

    def test_known_midnights_2027(self):
        by_city = {a.city: a for a in self.wave}
        # Taipei midnight 2027-01-01 = 2026-12-31 16:00 UTC.
        self.assertEqual(
            by_city["Taipei"].midnight_utc,
            datetime(2026, 12, 31, 16, 0, tzinfo=timezone.utc),
        )
        # London keeps GMT in winter: midnight is 00:00 UTC on 1 Jan.
        self.assertEqual(
            by_city["London"].midnight_utc,
            datetime(2027, 1, 1, 0, 0, tzinfo=timezone.utc),
        )
        # Kathmandu's fractional offset puts it 15 min before Delhi.
        gap = by_city["Delhi"].midnight_utc - by_city["Kathmandu"].midnight_utc
        self.assertEqual(gap, timedelta(minutes=15))

    def test_span_is_25_hours(self):
        # +14 to -11 across the curated list.
        self.assertEqual(wave_span(self.wave), timedelta(hours=25))

    def test_offset_labels(self):
        by_city = {a.city: a for a in self.wave}
        self.assertEqual(by_city["Taipei"].offset_label(), "UTC+08:00")
        self.assertEqual(by_city["Kathmandu"].offset_label(), "UTC+05:45")
        self.assertEqual(by_city["New York"].offset_label(), "UTC-05:00")


class TestHelpers(unittest.TestCase):
    def test_format_delta(self):
        self.assertEqual(format_delta(timedelta(hours=3, minutes=5)), "in 3h 05m")
        self.assertEqual(format_delta(timedelta(hours=-2, minutes=-10)), "2h 10m ago")
        self.assertEqual(format_delta(timedelta(days=1, hours=2)), "in 1d 2h 00m")

    def test_progress_bar_clamps(self):
        self.assertEqual(progress_bar(0, width=4), "░░░░")
        self.assertEqual(progress_bar(1, width=4), "████")
        self.assertEqual(progress_bar(2, width=4), "████")
        self.assertEqual(progress_bar(-1, width=4), "░░░░")

    def test_next_new_year(self):
        self.assertEqual(
            next_new_year(datetime(2026, 12, 30, tzinfo=timezone.utc)), 2027
        )
        self.assertEqual(
            next_new_year(datetime(2027, 1, 1, 12, tzinfo=timezone.utc)), 2027
        )


if __name__ == "__main__":
    unittest.main()
