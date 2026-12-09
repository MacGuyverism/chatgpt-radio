"""One-off evening edition for the December 8 Eastern / December 9 UTC date."""
from datetime import datetime, timedelta, timezone

from astronomy import SearchMoonPhase, Time

PROFILE_TRIGGER = "briefsona-evening-2026-12-09"
UTC = timezone.utc

SECTIONS = [
    ("Opening headlines", "Opening headlines", 85, "Open with Briefsona Evening Edition."),
    ("Science and aerospace", "Science and technology", 620,
     "Lead with the best verified research and aerospace developments, including missions, launches or aviation when supported. Explain the evidence and why each matters."),
    ("Tonight’s sky", "Northern Rhode Island", 135,
     "Give a brief Northern Rhode Island skywatch. Explain the modeled Sun–Moon alignment, timing and visibility. Only mention other alignments or observing events when supported by supplied evidence."),
    ("U.S. politics", "United States", 585,
     "Report the most consequential developments in U.S. politics and government, including policy effects and attributed responses."),
    ("World politics", "World", 440,
     "Cover verified international political and diplomatic developments and why they matter."),
    ("Business and markets", "Business and markets", 640,
     "Report major business and economic developments and meaningful market moves, including explicit session dates and distinctions between open, close and futures."),
    ("Bitcoin and the crypto markets", "United States", 445,
     "Cover Bitcoin and the broader cryptocurrency market. Attribute and timestamp any prices or flow data. Explain verified drivers and distinguish interpretation from observation."),
    ("Crypto, quantum computing and AI", "Science and technology", 720,
     "Start with sourced news where available, then give an explanatory feature. Contrast the jobs done by blockchain verification and proof of work, quantum algorithms and classical AI accelerators. Explain the prospective risk to public-key signatures and distinguish it from hashing. Discuss migration coordination, practical hardware limitations, AI infrastructure competition and energy demand. Attribute dated claims and avoid attack instructions, speculation and investment advice."),
    ("Closing", "Closing", 35, "Close Briefsona Evening Edition."),
]

CATEGORIES = {
    "Science and aerospace": ("Aerospace", "Science"),
    "U.S. politics": ("National",),
    "World politics": ("World",),
    "Business and markets": ("Markets",),
    "Bitcoin and the crypto markets": ("Bitcoin", "Markets"),
    "Crypto, quantum computing and AI": ("Computing", "Bitcoin", "Science"),
}

TOPICS = {
    "Aerospace": "NASA OR ESA OR rocket launch OR spacecraft OR aviation",
    "Bitcoin": "Bitcoin OR cryptocurrency market OR stablecoin",
    "Computing": "quantum computing OR post-quantum cryptography OR AI chips OR AI data centers",
}


def sky_evidence(now, eastern):
    start = Time((now - timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%SZ"))
    new_moon = SearchMoonPhase(0, start, 7)
    if new_moon is None:
        raise RuntimeError("No calculated new moon in the evening skywatch window")
    local = datetime.fromisoformat(str(new_moon).replace("Z", "+00:00")).astimezone(eastern)
    timestamp = local.strftime("%A, %B %d at %I:%M %p %Z")
    return [{
        "source": "Astronomy Engine lunar phase calculation",
        "title": "New moon occurs " + timestamp,
        "article": (
            f"The new moon occurs {timestamp}. The Sun and Moon share the same apparent "
            "ecliptic longitude at new moon, and the near side of the Moon is mostly dark. "
            "This is a routine alignment in longitude. The Moon generally passes north or south "
            "of the Sun, so a new moon alone gives no reason to expect a solar eclipse. "
            "The Moon stays close to the Sun in the sky around new moon and is difficult to see. "
            "A darker sky farther from city lights can make faint objects easier to see when clouds permit. "
            "No location-specific cloud conditions are supplied."
        ),
    }]
