"""Generate one private review artifact with the Cleveland Museum of Art pilot fact."""
import datetime as dt
import json
import os
from pathlib import Path

from radio_production import produce


def main():
    if os.environ.get("RADIO_TEST_ONLY") != "1" or not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("The test runner requires test mode and its configured OpenAI credential")

    endpoint = "b0ef1c1e-2bba-5da0-aa27-b8969b120442"
    station = {
        "name": "Cleveland Museum of Art credit test",
        "minutes": 5,
        "instructions": ("Introduce a historical museum object, then give the institution, artwork title, artist, medium and approximate date. "
                         "Use only the catalog facts and omit historical interpretation. "
                         "One or two sentences per segment is enough."),
        "segments": [
            {"id": "open", "name": "Opening"},
            {"id": "history", "name": "Design History", "endpoint_ids": [endpoint], "duration_seconds": 60},
            {"id": "close", "name": "Closing"},
        ],
    }
    facts = json.loads(Path(os.environ["RUNNER_TEMP"], "cleveland-facts.json").read_text())
    out = Path("build")
    produce(dt.datetime.now(dt.timezone.utc).date(), station=station, directory=out,
            read_facts=lambda requested: facts if requested == endpoint else [])
    transcript = (out / "script.txt").read_text()
    print(transcript)
    if "cleveland museum of art" not in transcript.casefold():
        raise RuntimeError("The rendered script omitted the Cleveland Museum of Art credit")


if __name__ == "__main__":
    main()
