"""Run Morning Edition from Render's schedule or manual Trigger Run."""
import os

from radio_production import main

if __name__ == "__main__":
    os.environ.setdefault("RADIO_TEST_ONLY", "1")
    main()
