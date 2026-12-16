import logging
from datetime import datetime, timedelta, timezone

import httpx

from model.waterdata import WeatherConditions as W

log = logging.getLogger(__name__)

# Free, no API key. Covers about the last 3 months, which is plenty for uploads.
URL = "https://api.open-meteo.com/v1/forecast"

# the form's five boxes, mildest first, so max() picks the worst of the day
ORDER = [W.CLEAR, W.OVERCAST, W.SHOWERS, W.RAIN, W.STORM]


# WMO weather code -> form box. Snow and fog have no box on the form, so they
# land on Overcast.
def condition(code: int) -> W:
    if code in (0, 1):
        return W.CLEAR
    if code in (80, 81):
        return W.SHOWERS
    if code in (65, 67, 82) or code >= 95:
        return W.STORM
    if 51 <= code <= 67:
        return W.RAIN
    return W.OVERCAST


# Weather at the sampling spot for the 24 hours up to the sample, or None if the
# lookup fails. Returns the same field names as the reading.
async def lookup(lat: float, lon: float, when: datetime) -> dict | None:
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    end = when.astimezone(timezone.utc).replace(minute=0, second=0, microsecond=0)
    fmt = "%Y-%m-%dT%H:%M"
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m,precipitation,weather_code",
        "temperature_unit": "fahrenheit",
        "precipitation_unit": "inch",
        "timezone": "UTC",
        "start_hour": (end - timedelta(hours=24)).strftime(fmt),
        "end_hour": end.strftime(fmt),
    }
    try:
        async with httpx.AsyncClient(timeout=5) as c:
            r = await c.get(URL, params=params)
            r.raise_for_status()
    except httpx.HTTPError as e:
        # API down, or the date is outside its range: store the reading without weather
        log.warning(f"weather lookup failed: {e}")
        return None
    h = r.json()["hourly"]
    codes = [condition(c) for c in h["weather_code"] if c is not None]
    if not codes:
        return None
    return {
        "currWeather": codes[-1],
        "pastWeather": max(codes, key=ORDER.index),
        "airTempF": h["temperature_2m"][-1],
        "rain24hIn": round(sum(p or 0 for p in h["precipitation"]), 2),
    }
