# Water Station Backend

A FastAPI service that receives water-quality readings from the Water Station iOS app, validates them, and stores them in MongoDB. It also handles user accounts with JWT authentication.

For the project overview, see the [root README](../README.md).

## Tech stack

**Core**

- [FastAPI](https://fastapi.tiangolo.com/) (Python) with [uvicorn](https://www.uvicorn.org/)
- [MongoDB](https://www.mongodb.com/) via [PyMongo async](https://pymongo.readthedocs.io/) + [Beanie](https://beanie-odm.dev/) (async ODM) + [Pydantic](https://docs.pydantic.dev/) for validation
- [PyJWT](https://pyjwt.readthedocs.io/) for auth tokens, [bcrypt](https://pypi.org/project/bcrypt/) for password hashing
- [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/) for configuration from `.env`
- [httpx](https://www.python-httpx.org/) to call the [Open-Meteo](https://open-meteo.com/) weather API (free, no key)

**Tooling**

- [uv](https://docs.astral.sh/uv/) for dependencies and virtual environments
- [pytest](https://docs.pytest.org/) + [pytest-asyncio](https://pytest-asyncio.readthedocs.io/) + [httpx](https://www.python-httpx.org/) for tests
- [Ruff](https://docs.astral.sh/ruff/) for linting and formatting

## Requirements

- **Python 3.14 or newer.** `pyproject.toml` requires it. uv can install it for you with `uv python install 3.14`.
- **uv**: see the [install instructions](https://docs.astral.sh/uv/getting-started/installation/)
- **MongoDB**, either local (`mongod`) or a hosted cluster such as MongoDB Atlas

## Setup

```bash
cd Backend
uv sync                      # creates .venv and installs everything, including dev tools
cp .env.example .env         # then edit .env
```

### Environment variables

Settings are read from `Backend/.env` (see `config.py`). **Never commit `.env`.** It's already in `.gitignore`.

| Variable | Required | Default | Description |
|---|---|---|---|
| `MONGO_URI` | ✅ | — | MongoDB connection string, e.g. `mongodb://localhost:27017` |
| `JWT_SECRET` | ✅ | — | Secret used to sign login tokens. Use a long random string. |
| `DATABASE_NAME` | | `waterstation` | Database to use. Tests add `_test` to this name. |
| `JWT_ALGORITHM` | | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | | `60` | How long a login token stays valid |

To generate a secret:

```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

## Running

```bash
uv run uvicorn main:app --reload
```

- API: http://127.0.0.1:8000
- Interactive docs (try endpoints in the browser): http://127.0.0.1:8000/docs

**Testing from a real iPhone:** the phone can't reach `127.0.0.1` on your Mac. Start the server with `--host 0.0.0.0`, then set the app's `APIClient.baseURL` to your Mac's local IP address (for example `http://192.168.1.20:8000`).

## Seeding demo data

`seed.py` fills the database with realistic fake readings, which is useful for building the app's history screen.

```bash
uv run python seed.py          # 60 readings (default)
uv run python seed.py -n 200   # 200 readings
```

It uses a fixed random seed, so running it again won't create duplicates. The values follow the real field-data distributions (see the comments in `seed.py` and `docs/SCHEMA.md`).

## API endpoints

| Method | Path | Auth required | Description |
|---|---|---|---|
| `POST` | `/auth/register` | No | Create an account. Body: `name`, `email`, `password` (8–72 chars). Returns a token. `409` if the email is taken. |
| `POST` | `/auth/login` | No | Log in with `email` and `password`. Returns a token. `401` on bad credentials. |
| `GET` | `/auth/me` | **Yes** | The logged-in user's `id`, `name` and `email` |
| `POST` | `/waterdata` | Not yet* | Store a reading (see below) |
| `GET` | `/waterdata?limit=50&skip=0` | Not yet* | List readings, newest first. `limit` 1–200, `skip` ≥ 0 |
| `GET` | `/waterdata/{id}` | Not yet* | Get one reading. `404` if not found |

\* These are open for now because the iOS app doesn't have login yet. A protected version of `POST /waterdata` is ready in `routes/waterdata.py` to swap in once it does.

**Authenticated requests** send the token as a header:

```
Authorization: Bearer <access_token>
```

### `POST /waterdata`

Example body:

```json
{
  "source": "Deal Lake",
  "station": "Station 1",
  "conductivity": 410.5,
  "waterTemperature": 18.2,
  "dissolvedOxygen": 8.1,
  "saturationDO": 92.0,
  "ph": 7.4,
  "nitrate": 0.3,
  "turbidity": 4.0,
  "notes": "Algae near shore",
  "sampledAt": "2026-12-16T14:30:00Z",
  "latitude": 40.2268,
  "longitude": -74.0124,
  "deviceId": "2",
  "fieldMembers": "Marwan, Kevin"
}
```

- `source` must be one of the waterbodies in `model/waterdata.py` (`Waterbody`).
- `nitrate`, `ammonium`, `phosphate` and `pcFluoroSense` are optional. Each accepts a number or `"N/A"`, and defaults to `"N/A"`.
- `sampledAt` (when the sample was taken), `latitude`/`longitude` (phone GPS) and `deviceId` (the station's ID from Bluetooth) are optional. `created` is always the upload time, set by the server.
- `pastWeather`, `currWeather`, `airTempF` and `rain24hIn` are optional. If you send them, the weather values must match `WeatherConditions` exactly; otherwise the server fills them in (see [Automatic weather](#automatic-weather)).
- `fieldMembers` is a comma-separated list of names and is **required until login exists**.
- Responses:
  - **`201`**: stored
  - **`200`**: this exact reading was already stored, for example when the phone retried after losing signal. Duplicates are detected with a SHA-256 fingerprint of the reading.
  - **`422`**: validation error (missing or invalid field)

The full field list and types are in [docs/SCHEMA.md](docs/SCHEMA.md).

### Automatic weather

When a reading includes `sampledAt`, `latitude` and `longitude`, the server looks up the weather at that spot for the 24 hours before the sample (`service/weather.py`) and fills in `currWeather`, `pastWeather` (the worst conditions in those 24 hours), `airTempF` and `rain24hIn`.

- **Values sent by the field team always win.** The lookup only fills empty fields.
- It runs **after** the duplicate check, so a retried upload never calls the API again.
- If Open-Meteo is unreachable, or the date is outside its range (about the last 3 months), the reading is still stored, just without the weather values.
- The server needs outbound internet access to `api.open-meteo.com` for this to work.

## Project structure

```
Backend/
├── main.py            App entry point: creates FastAPI app, registers routers, DB lifespan
├── config.py          Settings loaded from .env
├── database.py        MongoDB connection and Beanie setup (register new models in DOCUMENT_MODELS)
├── seed.py            Fake demo data
├── model/             Beanie documents and Pydantic schemas (the database schema)
├── service/           Business logic: creating readings, weather lookup, users, password hashing, JWTs
├── routes/            HTTP endpoints; dependencies.py has the `protect` login check
├── tests/             pytest suite
└── docs/SCHEMA.md     Database schema documentation
```

How a request flows: **route** (HTTP, status codes) → **service** (logic) → **model** (validation and storage).

## Tests and linting

Tests need MongoDB running. They use a separate database (`waterstation_test` by default) that is wiped before and after each test, so your real data is never touched. The weather tests replace the Open-Meteo call with a fake, so they don't need internet access.

```bash
uv run pytest              # run all tests
uv run pytest -v           # with test names
uv run ruff check .        # lint
uv run ruff format .       # format
```

## Adding a new model

1. Create the Beanie `Document` in `model/`.
2. Add it to `DOCUMENT_MODELS` in `database.py`.
3. Update `docs/SCHEMA.md` **in the same pull request**.
4. Add tests in `tests/`.
