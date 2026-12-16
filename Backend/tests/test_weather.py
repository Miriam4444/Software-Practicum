from service import Waterdata as svc
from service.weather import condition

WEATHER = {"currWeather": "Showers (intermittent rain)", "pastWeather": "Storm (heavy rain)", "airTempF": 51.3, "rain24hIn": 0.8}


async def fake_lookup(lat, lon, when):
    return WEATHER


async def no_weather(lat, lon, when):
    return None


def placed(reading):
    reading.update(sampledAt="2026-12-01T15:30:00Z", latitude=40.22, longitude=-74.01, deviceId="1")
    return reading


async def test_weather_fills_only_the_gaps(client, reading, monkeypatch):
    monkeypatch.setattr(svc, "lookup", fake_lookup)
    del placed(reading)["currWeather"]
    r = await client.post("/waterdata", json=reading)
    assert r.status_code == 201
    body = r.json()
    assert body["currWeather"] == WEATHER["currWeather"]
    assert body["pastWeather"] == "Overcast"  # the field team's entry wins
    assert body["airTempF"] == 51.3
    assert body["deviceId"] == "1"


async def test_upload_survives_weather_outage(client, reading, monkeypatch):
    monkeypatch.setattr(svc, "lookup", no_weather)
    del placed(reading)["currWeather"]
    r = await client.post("/waterdata", json=reading)
    assert r.status_code == 201
    assert r.json()["currWeather"] is None


def test_wmo_codes_map_to_form_boxes():
    assert condition(0).value == "CLEAR/SUNNY"
    assert condition(3).value == "Overcast"
    assert condition(80).value == "Showers (intermittent rain)"
    assert condition(63).value == "Rain (steady rain)"
    assert condition(95).value == "Storm (heavy rain)"
