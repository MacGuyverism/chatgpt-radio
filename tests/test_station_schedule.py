import unittest
from datetime import date, datetime, time, timezone
from radio_schedule import due_releases, releases_on


class StationTime(unittest.TestCase):
    def times(self, day, hour, **options):
        return [r.strftime("%H:%M") for r in releases_on(day, local_time=time(hour,30),
                zone="America/New_York", anchor=date(2024,1,1), **options)]

    def test_gap_and_fold(self):
        self.assertEqual(self.times(date(2026,3,8),2,frequency="twice_daily"), ["07:00","18:30"])
        self.assertEqual(self.times(date(2026,11,1),1,frequency="twice_daily"), ["05:30","18:30"])

    def test_month_end(self):
        self.assertEqual(self.times(date(2024,2,29),7,frequency="monthly",month_day=31), ["12:30"])
        self.assertEqual(self.times(date(2025,2,28),7,frequency="monthly",month_day=31), ["12:30"])

    def test_dispatch_window_crosses_midnight_without_backfilling(self):
        release = datetime(2026, 12, 7, 5, 15, tzinfo=timezone.utc)
        options = dict(frequency="daily", local_time=time(0, 15), zone="America/New_York",
                       anchor=date(2026, 1, 1), weekdays=tuple(range(7)), effective_at=release)
        self.assertEqual(due_releases(release.replace(hour=4, minute=30), **options), [release])
        self.assertEqual(due_releases(release.replace(hour=4, minute=29), **options), [])
        self.assertEqual(due_releases(release.replace(hour=6, minute=15), **options), [])
        self.assertEqual(due_releases(release, **(options | {"effective_at": release.replace(minute=16)})), [])
