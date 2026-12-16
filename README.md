# Water Station

Water Station is an IoT water-quality monitoring system for community volunteers. Sensor stations sit beside local lakes and ponds. A volunteer walks up to a station, the Water Station iPhone app collects the station's readings over Bluetooth, and the app uploads them to a shared database. That data helps track the health of local waterways over time.

Built for the SE 485 Software Practicum at Monmouth University.

**App wireframe (Figma):** [view the prototype](https://www.figma.com/proto/SRzM5WJhqZSJej8ByngOvN/Figma-agent-Playground--Community-?node-id=1035348-2126&t=0CI61k8pSUzHKWyt-1&scaling=min-zoom&content-scaling=fixed&page-id=7%3A2&starting-point-node-id=1035346%3A1942&show-proto-sidebar=1)

## What it measures

- Water temperature
- pH
- Dissolved oxygen (mg/L and % saturation)
- Conductivity (µS/cm)
- Water clarity (Secchi depth / turbidity)
- Optional nutrient tests (nitrate, ammonium, phosphate) and PhycoCyanin (FluoroSense)
- When and where the sample was taken (time, GPS, station device ID)
- Weather at sampling time and over the previous 24 hours, plus air temperature and rainfall. The backend can fill these in automatically from the sample's time and location.
- Free-text field notes

## How it works

```
 ┌───────────────┐   Bluetooth LE    ┌──────────────┐   HTTPS / JSON   ┌──────────────┐      ┌──────────┐
 │ Sensor station│ ────────────────▶ │  iPhone app  │ ───────────────▶ │ FastAPI API  │ ───▶ │ MongoDB  │
 │  (IoT device) │  chunked JSON     │  (SwiftUI)   │  POST /waterdata │  (Python)    │      │          │
 └───────────────┘  + "EOM" marker   └──────────────┘                  └──────────────┘      └──────────┘
```

1. **Measure:** A volunteer visits a station and takes readings with its sensors.
2. **Connect:** The app pairs with the station over Bluetooth Low Energy and receives the readings, with no manual data entry.
3. **Sync:** The app uploads each reading to the backend API, which validates it, fills in any missing weather from the [Open-Meteo](https://open-meteo.com/) weather API, and stores it in MongoDB.
4. **Route:** The stored data can then be used for tracking, analysis and reporting.

## Repository layout

```
.
├── Backend/              FastAPI + MongoDB API (Python, uv)        → Backend/README.md
│   └── docs/SCHEMA.md    Database schema (source of truth: Backend/model/)
├── softwarePracticum/    iOS app (SwiftUI, Xcode project)          → softwarePracticum/README.md
├── tools/
│   └── ReceiverApp/      Standalone BLE receiver used for testing  → tools/ReceiverApp/README.md
├── docs/                 Course requirements, plans, design mockups, team notes
├── CONTRIBUTING.md       Branching, pull requests, and checks
└── README.md             You are here
```

## Quick start

You need **both** parts running to test the full flow.

**1. Backend** (needs Python 3.14+, [uv](https://docs.astral.sh/uv/), and a running MongoDB)

```bash
cd Backend
cp .env.example .env        # then fill in MONGO_URI and JWT_SECRET
uv sync
uv run uvicorn main:app --reload
```

The API runs at http://127.0.0.1:8000, with interactive docs at http://127.0.0.1:8000/docs. Full details are in [Backend/README.md](Backend/README.md).

**2. iOS app** (needs Xcode 26+)

Open `softwarePracticum/softwarePracticum.xcodeproj` in Xcode, choose an iPhone simulator, and press Run. To test Bluetooth you need a real device. Full details are in [softwarePracticum/README.md](softwarePracticum/README.md).

## Project status

| Area | Status |
|---|---|
| Backend: store and list readings | ✅ Working, with tests |
| Backend: user accounts (register, login, JWT) | ✅ Working, with tests |
| Backend: sample time, GPS, device ID, automatic weather | ✅ Working, with tests |
| iOS app: send sample time, GPS and device ID | 🚧 Backend is ready; the app doesn't send these yet |
| iOS app: screens and navigation | ✅ Working |
| iOS app: receive readings over Bluetooth | ✅ Working with the test sender |
| iOS app: upload a reading to the backend | ✅ Working (sample reading) |
| iOS app: upload readings received over Bluetooth | 🚧 Not wired up yet |
| iOS app: login and registration with the backend | 🚧 UI only. The app asks for a phone number but the backend uses email and password, so this still has to be decided |
| Protecting `/waterdata` with login | 🚧 Waiting on app login |

## Team

| Member | Main areas |
|---|---|
| [@Miriam4444](https://github.com/Miriam4444) | iOS app setup, networking (`APIClient`, `WaterTestingService`) |
| Lucas Vandenakker | iOS screens, Bluetooth receiver integration |
| [@GarrettBoag](https://github.com/GarrettBoag) | Bluetooth sender/receiver test apps, emulator |
| [@kgem2027](https://github.com/kgem2027) | Backend API, tests, Swift ↔ backend connection |
| Marwan Elgoghel | Backend schema, seed data, read endpoints, sample time/location and weather lookup |

## Documentation

- [Backend/README.md](Backend/README.md): set up, run and test the API, with a list of endpoints
- [Backend/docs/SCHEMA.md](Backend/docs/SCHEMA.md): database collections and fields
- [softwarePracticum/README.md](softwarePracticum/README.md): app screens, Bluetooth protocol, connecting to the backend
- [CONTRIBUTING.md](CONTRIBUTING.md): how we work in this repo
- [docs/](docs/): course requirements and planning documents
