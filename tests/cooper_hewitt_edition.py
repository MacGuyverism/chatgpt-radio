"""Generate one private review artifact with the Cooper Hewitt pilot fact."""
import datetime as dt
import json
import os
from pathlib import Path

from radio_production import produce


def main():
    if os.environ.get("RADIO_TEST_ONLY") != "1" or not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("The test runner requires test mode and its configured OpenAI credential")

    endpoint = "7a6ec126-2e83-5e9c-9db2-9b27db500bcd"
    station = {
        "name": "Cooper Hewitt credit test",
        "minutes": 5,
        "instructions": ("Introduce a historical museum object, then give the institution, model, designer and year. "
                         "The collection record makes no claim about performance, priority or influence. "
                         "One or two sentences per segment is enough."),
        "segments": [
            {"id": "open", "name": "Opening"},
            {"id": "history", "name": "Design History", "endpoint_ids": [endpoint], "duration_seconds": 60},
            {"id": "close", "name": "Closing"},
        ],
    }
    facts = json.loads(Path(os.environ["RUNNER_TEMP"], "cooper-hewitt-facts.json").read_text())
    out = Path("build")
    produce(dt.datetime.now(dt.timezone.utc).date(), station=station, directory=out,
            read_facts=lambda requested: facts if requested == endpoint else [])
    transcript = (out / "script.txt").read_text()
    print(transcript)
    if "cooper hewitt" not in transcript.casefold():
        raise RuntimeError("The rendered script omitted the Cooper Hewitt credit")


if __name__ == "__main__":
    main()
