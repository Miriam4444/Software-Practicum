# Database Schema

MongoDB, database `waterstation` (tests use `waterstation_test`). Mongo doesn't
enforce a schema itself: the Beanie models in `model/` are the source of truth,
and this page should be updated in the same PR as any change to them.

```mermaid
erDiagram
    Users {
        ObjectId _id PK
        string name
        string email UK
        string hashed_password
        bool is_active
        datetime created_at
    }
    Waterdata {
        ObjectId _id PK
        enum source
        string station
        float conductivity
        float waterTemperature
        float dissolvedOxygen
        float saturationDO
        float ph
        float_or_NA nitrate
        float_or_NA ammonium
        float_or_NA phosphate
        float turbidity
        float_or_NA pcFluoroSense
        enum pastWeather
        enum currWeather
        datetime sampledAt
        float latitude
        float longitude
        string deviceId
        float airTempF
        float rain24hIn
        string notes
        string fieldMembers
        datetime created
        string fingerprint UK
    }
    Users |o..o{ Waterdata : "fieldMembers, by name only"
```

Users and Waterdata are not linked yet: `fieldMembers` holds plain names. Once
the frontend has login, the uploader should be stored as a reference to Users.

## Users

Model: `model/Users.py`

| Field | Type | Rules |
|---|---|---|
| `_id` | ObjectId | set by Mongo |
| `name` | string | required |
| `email` | string | valid email, stored lowercase, **unique index** |
| `hashed_password` | string | bcrypt hash, never the password itself |
| `is_active` | bool | default `true`; inactive users can't use a token |
| `created_at` | datetime (UTC) | set by the server |

## Waterdata

Model: `model/waterdata.py`. One document per sensor reading.

| Field | Type | Rules |
|---|---|---|
| `_id` | ObjectId | set by Mongo |
| `source` | enum `Waterbody` | one of the 12 waterbodies below |
| `station` | string | 1-100 chars |
| `conductivity` | float | >= 0 |
| `waterTemperature` | float | |
| `dissolvedOxygen` | float | >= 0 |
| `saturationDO` | float | >= 0 |
| `ph` | float | 0-14 |
| `nitrate` | float or `"N/A"` | >= 0, default `"N/A"` |
| `ammonium` | float or `"N/A"` | >= 0, default `"N/A"` |
| `phosphate` | float or `"N/A"` | >= 0, default `"N/A"` |
| `turbidity` | float | >= 0 |
| `pcFluoroSense` | float or `"N/A"` | >= 0, default `"N/A"` |
| `pastWeather` | enum `WeatherConditions` | optional; worst weather in the 24 h before the sample. Filled from the weather API if not sent |
| `currWeather` | enum `WeatherConditions` | optional; weather at sampling time. Filled from the weather API if not sent |
| `notes` | string | optional, max 2000 chars |
| `sampledAt` | datetime | optional; when the sample was taken (phone clock or device `sentAt`) |
| `latitude`, `longitude` | float | optional; phone GPS at sampling time, -90..90 and -180..180 |
| `deviceId` | string | optional, max 100 chars; the station's id as it arrives over Bluetooth |
| `airTempF` | float | optional; air temperature (F). Filled from the weather API if not sent |
| `rain24hIn` | float | optional, >= 0; rain in the 24 h before the sample (inches), from the weather API |
| `fieldMembers` | string | comma-separated names, 1-300 chars |
| `created` | datetime (UTC) | when the server stored it, not when the sample was taken |
| `fingerprint` | string | sha256 of the submitted reading, **unique index** (see below) |

`Waterbody`: Fletcher Lake, Deal Lake, Jackson Woods, Lake Como,
Lake Takanassee / Whale Pond Brook, Shadow Lake, Silver Lake, Spring Lake,
Sunset Lake, Sylvan Lake, Wesley Lake, Wreck Pond.

`WeatherConditions`: Storm (heavy rain), Rain (steady rain),
Showers (intermittent rain), Overcast, CLEAR/SUNNY.

## Weather lookup

When a reading has `sampledAt`, `latitude` and `longitude`, the server looks
up the weather there for the 24 hours up to the sample (`service/weather.py`,
Open-Meteo, free, no key) and fills `currWeather`, `pastWeather`, `airTempF`
and `rain24hIn`. Rules:

- What the field team sent always wins; the lookup only fills empty fields.
- It runs after the duplicate check, so a retried upload never calls the API.
- If the API is down or the date is out of its range (about the last 3
  months), the reading is stored without weather instead of failing.
- WMO weather codes map to the form's five boxes; snow and fog have no box and
  count as Overcast. `pastWeather` is the worst box of the 24 hours.

Rain over the days before a sample is what the client's own data adds by hand
(the export's 1, 2, 3, 7 and 14 day rainfall columns); `rain24hIn` is the
first of those, stored automatically.

## Indexes

| Collection | Index | Why |
|---|---|---|
| Users | `email`, unique | one account per email; fast login lookup |
| Waterdata | `fingerprint`, unique, partial (only where it's a string) | a retried upload returns the stored reading instead of a duplicate; partial so readings stored before this field existed are allowed |
| Waterdata | `created` desc, `_id` desc | `GET /waterdata` lists newest first with paging, without sorting the whole collection |

Beanie creates these on startup (`init_beanie` in `database.py`).

## Sample data

`seed.py` fills the database with fake readings across all 12 waterbodies,
spread over the last 90 days:

```bash
uv run python seed.py          # 60 readings
uv run python seed.py -n 200   # more
```

It uses a fixed random seed, so running it again adds nothing new. The values
follow the client's real data (next section): the form's dropdown steps, the
real spread of each measurement, and how often each test is skipped.

## Compared with the client's real data

Prof. Lakshmanan sent two files to model the database from: the CLOnet field
form definition (10/15) and a CSV export of the readings entered through it so
far (9/18). The CSV is not in this repo: it holds volunteers' names, emails and
IP addresses.

What the export holds: 2,491 field visits from May 2019 to Aug 2026, all 12
waterbodies (Deal Lake 692, Lake Como 390, Silver Lake 343, ... Fletcher Lake
27), at 39 named sampling sites.

| Measurement | Real range (1st-99th pct) | Skipped |
|---|---|---|
| Water temperature (C) | 3.4 - 32.2 | 0% |
| Conductivity (uS) | 2 - 7,390, median 301 | 3% |
| Dissolved oxygen (ppm) | 1 - 16 | 3% |
| % saturation DO | 11 - 175 | 6% |
| pH | 5.5 - 9.5 | 29% |
| Nitrate (ppm) | 0 - 7 | 99% |
| Ammonium (ppm) | 0 - 2 | 90% |
| Phosphate (ppm) | only 4 readings, all 10 | ~100% |
| Secchi depth (ft) | 0.25 - 3.4 | 13% |
| PC FluoroSense | 0 - 199 | 66% |
| Air temperature (F) | 30 - 91 | 2% |

Where our model differs from the real form. These are proposals: each one
changes the API the iOS app sends to, so they need the team's agreement.

| Form field | Our model | Gap |
|---|---|---|
| Date + Time (required) | `sampledAt` (optional) | **added**; the app needs to send it |
| Current Air Temp F (required) | `airTempF` | **added**; filled from the weather API when not sent |
| Weather in Past 24 Hours (checkboxes, several allowed) | one `WeatherConditions` value | can't store "Overcast + Showers" |
| "Clear/Sunny" | `"CLEAR/SUNNY"` | spelling differs, so real data won't import as is |
| Turbidity = Secchi depth in feet | `turbidity`, no unit | rename or document the unit |
| pH, conductivity, DO required | required | the real data skips pH 29% of the time; an import needs them optional |
| Station (free text) | `station` | real entries are messy ("East", "east", "East End"); the export also has a site code (`DLEE`, `Sil_W`, 39 of them) that would make a cleaner location |
| Submitted By + Email | `fieldMembers` names only | no link to a user yet |

Also missing compared with the team's requirements: a Devices collection (the
Device status screen), and phone number, units, notifications and auto-connect
on Users (Account settings).

## Known gaps

- `sampledAt`, location and `deviceId` exist but the app doesn't send them yet.
- Skipped tests are the string `"N/A"` instead of `null`, which makes averages
  and charts harder.
- No reference from a reading to the user who uploaded it.
