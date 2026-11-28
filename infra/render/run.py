"""Start at 06:15 Eastern using the two corresponding UTC cron ticks."""
import datetime as dt
import os

from radio_production import main
from radio_storage import EASTERN

if __name__ == "__main__":
    now = dt.datetime.now(EASTERN)
    os.environ.setdefault("RADIO_TEST_ONLY", "1")
    if os.environ["RADIO_TEST_ONLY"] == "1" or (now.hour == 6 and now.minute >= 15):
        main()
    else:
        print(f"Skipping alternate UTC tick at {now.isoformat()}")
