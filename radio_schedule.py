"""Station-local recurrence. Returned release instants are always UTC."""
import calendar
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo


def releases_on(day, *, frequency, local_time, zone, anchor, weekdays=(), month_day=None):
    if day < anchor or frequency == "manual":
        return []
    if frequency in ("daily", "weekly"):
        if day.weekday() not in weekdays:
            return []
    elif frequency == "alternate":
        if (day - anchor).days % 2:
            return []
    elif frequency == "monthly":
        if month_day is None or not 1 <= month_day <= 31:
            raise ValueError("Monthly release day must be 1–31")
        if day.day != min(month_day, calendar.monthrange(day.year, day.month)[1]):
            return []
    elif frequency != "twice_daily":
        raise ValueError("Unknown recurrence")
    tz = ZoneInfo(zone)
    times = [local_time]
    if frequency == "twice_daily":
        times.append(local_time.replace(hour=(local_time.hour + 12) % 24))
    releases = []
    for clock in sorted(times):
        wall = datetime.combine(day, clock)
        while True:
            instant = wall.replace(tzinfo=tz, fold=0).astimezone(timezone.utc)
            if instant.astimezone(tz).replace(tzinfo=None) == wall:
                releases.append(instant)
                break
            wall += timedelta(minutes=1)
    return sorted(set(releases))
