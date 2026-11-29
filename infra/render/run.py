"""Start at 06:15 Eastern using the two corresponding UTC cron ticks."""
import datetime as dt
import os

from radio_production import main
from radio_storage import EASTERN

if __name__ == "__main__":
    now = dt.datetime.now(EASTERN)
    os.environ.setdefault("RADIO_TEST_ONLY", "1")
    if dt.time(6, 15) <= now.time() < dt.time(7):
        main()
    else:
        print(f"Skipping alternate UTC tick at {now.isoformat()}")
