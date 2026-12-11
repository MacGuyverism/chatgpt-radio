"""Fetch attributed forecast facts using the NWS coordinate and grid APIs."""
import datetime as dt
import json
import math
import re
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

ORIGIN = "https://api.weather.gov"
GRID = re.compile(r"https://api\.weather\.gov/gridpoints/[A-Z]{3}/-?\d+,-?\d+/forecast")
MAX_BYTES = 512 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def read_forecast_json(url, user_agent):
    request = Request(url, headers={"User-Agent": user_agent, "Accept": "application/geo+json"})
    with build_opener(NoRedirect()).open(request, timeout=10) as response:
        body = response.read(MAX_BYTES + 1)
    if len(body) > MAX_BYTES:
        raise ValueError("NWS response too large")
    return json.loads(body)["properties"]


def forecast_time(value):
    timestamp = dt.datetime.fromisoformat(value)
    if timestamp.tzinfo is None:
        raise ValueError("NWS time lacks a time zone")
    return timestamp


def nws_forecast(point, release, user_agent, *, now=None, read=read_forecast_json):
    if not isinstance(point, dict) or not user_agent:
        return []
    now = now or dt.datetime.now(dt.timezone.utc)
    try:
        lat, lon = point["latitude"], point["longitude"]
        if type(lat) not in (int, float) or type(lon) not in (int, float):
            return []
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            return []
        grid = read(f"{ORIGIN}/points/{lat:.4f},{lon:.4f}", user_agent)
        url = grid["forecast"]
        if not GRID.fullmatch(url):
            return []
        place = grid["relativeLocation"]["properties"]
        city, state = place["city"], place["state"]
        if not re.fullmatch(r"[\w .’'-]{1,80}", city) or not re.fullmatch(r"[A-Z]{2}", state):
            return []
        forecast = read(url, user_agent)
        issue = forecast_time(forecast["updateTime"])
        if not now - dt.timedelta(hours=24) <= issue <= now + dt.timedelta(minutes=5):
            return []
        facts = []
        for period in forecast["periods"]:
            start, end = (forecast_time(period[key]) for key in ("startTime", "endTime"))
            if end <= max(now, release) or start >= release + dt.timedelta(days=3) or end <= start:
                continue
            temperature, unit = period.get("temperature"), period.get("temperatureUnit")
            if type(temperature) not in (int, float) or not math.isfinite(temperature) or unit not in ("F", "C"):
                continue
            note = f"Forecast for {city}, {state}: {temperature}°{unit} from {start.isoformat()} to {end.isoformat()}."
            wind = period.get("windSpeed")
            if isinstance(wind, str) and re.fullmatch(r"\d+(?: to \d+)? (?:mph|km/h|kt)", wind):
                note += f" Forecast wind {wind}."
            precipitation = (period.get("probabilityOfPrecipitation") or {}).get("value")
            if type(precipitation) is int and 0 <= precipitation <= 100:
                note += f" Chance of precipitation {precipitation}%."
            facts.append({
                "title": f"NWS forecast for {city}, {state} starting {start.isoformat()}",
                "category": "Weather", "url": url,
                "article": f"{note} NWS forecast updated {issue.isoformat()}.",
                "credit": "National Weather Service",
                "corroboration": "Official forecast for this grid and interval only.",
                "ai_conditions": "Report predictions as forecasts. Do not infer observations or alerts.",
            })
            if len(facts) == 6:
                break
        return facts
    except (URLError, OSError, ValueError, KeyError, TypeError, AttributeError):
        return []
