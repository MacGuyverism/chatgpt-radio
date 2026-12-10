"""Generate one private review artifact with the U.S. Bureau of Labor Statistics pilot fact."""
import datetime as dt
import json
import os
from pathlib import Path

from radio_production import produce


def main():
    if os.environ.get("RADIO_TEST_ONLY") != "1" or not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("The test runner requires test mode and its configured OpenAI credential")

    endpoint = "70e2e22f-b455-547b-9399-838f12ef2d52"
    station = {
        "name": "U.S. Bureau of Labor Statistics credit test",
        "minutes": 5,
        "instructions": ("The feature should contain exactly this factual sentence and no other claims: "
                         "The U.S. Bureau of Labor Statistics reported a seasonally adjusted U.S. unemployment rate of 4.0 percent for November 2026. "
                         "The other segments should only greet listeners and sign off. Avoid speculation about disclosure or follow-up."),
        "segments": [
            {"id": "open", "name": "Opening", "duration_seconds": 5},
            {"id": "history", "name": "Government", "endpoint_ids": [endpoint], "duration_seconds": 16},
            {"id": "close", "name": "Closing", "duration_seconds": 5},
        ],
    }
    facts = json.loads(Path(os.environ["RUNNER_TEMP"], "bls-facts.json").read_text())
    out = Path("build")
    produce(dt.datetime.now(dt.timezone.utc).date(), station=station, directory=out,
            read_facts=lambda requested: facts if requested == endpoint else [])
    transcript = (out / "script.txt").read_text()
    print(transcript)
    if any(term not in transcript.casefold() for term in ('bureau of labor statistics', 'november 2026', 'unemployment', 'seasonally adjusted')):
        raise RuntimeError("The rendered script omitted a required catalog fact or source credit")


if __name__ == "__main__":
    main()
