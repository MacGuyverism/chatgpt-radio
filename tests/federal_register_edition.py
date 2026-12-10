"""Generate one private review artifact with the Federal Register pilot fact."""
import datetime as dt
import json
import os
from pathlib import Path

from radio_production import produce


def main():
    if os.environ.get("RADIO_TEST_ONLY") != "1" or not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("The test runner requires test mode and its configured OpenAI credential")

    endpoint = "db1444db-342b-583f-9cd5-e20dbc73b593"
    station = {
        "name": "Federal Register credit test",
        "minutes": 5,
        "instructions": ("Report the publication of one presidential document. State its identifier 2026-25041 exactly, the issuing agency and the publication date December 9, 2026.  "
                         "Use only the catalog facts and omit historical interpretation. "
                         "Use the Federal Register source credit and only these publication facts. Omit the substance of the document."),
        "segments": [
            {"id": "open", "name": "Opening"},
            {"id": "history", "name": "Government", "endpoint_ids": [endpoint], "duration_seconds": 60},
            {"id": "close", "name": "Closing"},
        ],
    }
    facts = json.loads(Path(os.environ["RUNNER_TEMP"], "federal-register-facts.json").read_text())
    out = Path("build")
    produce(dt.datetime.now(dt.timezone.utc).date(), station=station, directory=out,
            read_facts=lambda requested: facts if requested == endpoint else [])
    transcript = (out / "script.txt").read_text()
    print(transcript)
    if any(term not in transcript.casefold() for term in ("federal register", "2026-25041", "executive office of the president", "presidential document", "december 9, 2026")):
        raise RuntimeError("The rendered script omitted a required catalog fact or source credit")


if __name__ == "__main__":
    main()
