"""Generate one private review artifact with the Board of Governors of the Federal Reserve System pilot fact."""
import datetime as dt
import json
import os
from pathlib import Path

from radio_production import produce


def main():
    if os.environ.get("RADIO_TEST_ONLY") != "1" or not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("The test runner requires test mode and its configured OpenAI credential")

    endpoint = "f1e27e16-a90b-5cd2-9e53-fea2079bd9d4"
    station = {
        "name": "Board of Governors of the Federal Reserve System credit test",
        "minutes": 5,
        "instructions": ("The feature should contain exactly this factual sentence and no other claims: "
                         "The Board of Governors of the Federal Reserve System published the Federal Open Market Committee statement on December 9, 2026. "
                         "The other segments should only greet listeners and sign off. Avoid speculation about disclosure or follow-up."),
        "segments": [
            {"id": "open", "name": "Opening", "duration_seconds": 5},
            {"id": "history", "name": "Government", "endpoint_ids": [endpoint], "duration_seconds": 16},
            {"id": "close", "name": "Closing", "duration_seconds": 5},
        ],
    }
    facts = json.loads(Path(os.environ["RUNNER_TEMP"], "fed-facts.json").read_text())
    out = Path("build")
    produce(dt.datetime.now(dt.timezone.utc).date(), station=station, directory=out,
            read_facts=lambda requested: facts if requested == endpoint else [])
    transcript = (out / "script.txt").read_text()
    print(transcript)
    if any(term not in transcript.casefold() for term in ('federal reserve', 'december 9, 2026', 'federal open market committee', 'statement')):
        raise RuntimeError("The rendered script omitted a required catalog fact or source credit")


if __name__ == "__main__":
    main()
