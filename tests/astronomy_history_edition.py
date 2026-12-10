"""Generate one private review artifact with the Cooper Hewitt pilot fact."""
import datetime as dt
from zoneinfo import ZoneInfo
import json
import os
from pathlib import Path

from radio_production import produce
from radio_audio import validate_chapters


def main():
    if os.environ.get("RADIO_TEST_ONLY") != "1" or not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("The test runner requires test mode and its configured OpenAI credential")

    facts = json.loads(Path(os.environ["RUNNER_TEMP"], "astronomy-history-facts.json").read_text())
    astronomy = [endpoint for endpoint, rows in facts.items() if rows[0]["category"] == "Astronomy & Space"]
    history = [endpoint for endpoint, rows in facts.items() if rows[0]["category"] == "History"]
    station = {
        "name": "Astronomy and History",
        "minutes": 7,
        "instructions": ("The two feature segments have a three-minute budget each. Use the supplied "
                         "catalog facts and dated observatory release references. Cite the institutions. "
                         "Describe the release dates as archival context and omit unverified scientific "
                         "findings. Shorten a report when the factual material is sparse."),
        "segments": [
            {"id": "open", "name": "Opening", "duration_seconds": 30},
            {"id": "astronomy", "name": "Astronomy & Space", "endpoint_ids": astronomy, "duration_seconds": 180},
            {"id": "history", "name": "History", "endpoint_ids": history, "duration_seconds": 180},
            {"id": "close", "name": "Closing", "duration_seconds": 30},
        ],
    }
    out = Path("build")
    audio, _ = produce(dt.datetime.now(ZoneInfo("America/New_York")).date(), station=station, directory=out,
                       read_facts=facts.__getitem__)
    titles = [chapter["title"] for chapter in validate_chapters(audio)["chapters"]]
    if not {"Astronomy & Space", "History"}.issubset(titles):
        raise RuntimeError("Both requested feature segments must be present")
    transcript = (out / "script.txt").read_text()
    print(transcript)
    for names in (("hubble", "southern observatory"), ("cooper hewitt", "whitney", "national gallery")):
        if not any(name in transcript.casefold() for name in names):
            raise RuntimeError("The rendered script omitted source credit for a feature segment")


if __name__ == "__main__":
    main()
