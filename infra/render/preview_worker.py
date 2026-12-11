"""Render entry point for one preview station queue tick."""
import os
import runpy

PREVIEW_URL = "https://ajzdjudlckbciipuliyr.supabase.co"

if __name__ == "__main__":
    if os.environ.get("SUPABASE_URL") != PREVIEW_URL:
        raise SystemExit("Preview worker requires the preview Supabase URL")
    for key in ("SUPABASE_SECRET_KEY", "OPENAI_API_KEY"):
        if not os.environ.get(key):
            raise SystemExit(f"Preview worker missing {key}")
    print("Checking the preview station queue", flush=True)
    runpy.run_module("radio_station_worker", run_name="__main__")
    print("Preview station queue check finished", flush=True)
