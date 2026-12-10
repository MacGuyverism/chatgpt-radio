"""Generate one private review artifact with the The Metropolitan Museum of Art pilot fact."""
import datetime as dt
import json
import os
from pathlib import Path

from radio_production import produce


def main():
    if os.environ.get("RADIO_TEST_ONLY") != "1" or not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("The test runner requires test mode and its configured OpenAI credential")

    endpoint = "1ad25a0d-7bff-57c4-96c5-b1bb7960d96c"
    station = {
        "name": "The Metropolitan Museum of Art credit test",
        "minutes": 5,
        "instructions": 'The feature must say exactly: The Metropolitan Museum of Art catalogs the artwork titled Wheat Field with Cypresses as oil on canvas, by Vincent van Gogh, dated 1889. Treat Wheat Field with Cypresses as the title and only Vincent van Gogh as the artist. The other segments may greet and sign off. Use only the stated catalog facts. Do not add museum opinions, history, style or significance.',
        "segments": [
            {"id": "open", "name": "Opening", "duration_seconds": 5},
            {"id": "history", "name": "Design History", "endpoint_ids": [endpoint], "duration_seconds": 13},
            {"id": "close", "name": "Closing", "duration_seconds": 5},
        ],
    }
    facts = json.loads(Path(os.environ["RUNNER_TEMP"], "met-facts.json").read_text())
    out = Path("build")
    produce(dt.datetime.now(dt.timezone.utc).date(), station=station, directory=out,
            read_facts=lambda requested: facts if requested == endpoint else [])
    transcript = (out / "script.txt").read_text()
    print(transcript)
    if any(term not in transcript.casefold() for term in ("metropolitan museum of art", "wheat field with cypresses", "vincent van gogh", "oil on canvas", "1889")):
        raise RuntimeError("The rendered script omitted a required catalog fact or source credit")


if __name__ == "__main__":
    main()
