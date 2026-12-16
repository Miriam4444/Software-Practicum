# Water Station iOS App

A SwiftUI app that connects to a Water Station sensor over Bluetooth Low Energy, shows the readings as they arrive, and uploads them to the [backend](../Backend/README.md).

## Requirements

- **Xcode 26 or newer**
- Deployment targets: iOS 18.6, macOS 26.6, visionOS 27. The target is mainly used on **iPhone**.
- **A real device to test Bluetooth.** The iOS Simulator has no Bluetooth.
- The backend running (see [Backend/README.md](../Backend/README.md)) to test uploads

## Running the app

1. Open `softwarePracticum/softwarePracticum.xcodeproj` in Xcode.
2. Select the `softwarePracticum` scheme and an iPhone simulator or a connected iPhone.
3. Press **Run** (⌘R).
4. The first time the app uses Bluetooth, iOS asks for permission. Tap **Allow**.

> **Note:** All source files live in `softwarePracticum/softwarePracticum/`. That's the folder the Xcode project builds. Don't add code anywhere else.

## Connecting to the backend

The backend address is set in `Networking/APIClient.swift`:

```swift
static let baseURL = URL(string: "http://127.0.0.1:8000")!
```

- **Simulator:** `127.0.0.1` works as-is, because the simulator shares your Mac's network.
- **Real iPhone:** change it to your Mac's local IP address (for example `http://192.168.1.20:8000`), and start the backend with `--host 0.0.0.0`. Your phone and Mac must be on the same Wi-Fi.

## Screens

The app opens on **Login**. After logging in or registering, a tab bar shows the four main screens.

| Screen | File | What it does | Status |
|---|---|---|---|
| **Login** | `Views/LoginView.swift` | Volunteers enter their phone number to log in. New users can tap **Register**. | UI only. Backend login still to do. |
| **Register** | `Views/RegistrationView.swift` | Sign up with name and phone number. Checks that a name is entered and that the phone number has at least 10 digits. | UI only. Backend registration still to do. |
| **Devices** (Receiver) | `Views/DeviceStatusView.swift` (`ReceiverView`) | Scans for a sensor station, connects automatically, and lists each reading as it arrives (temperature, pH, conductivity, turbidity, dissolved oxygen, time). Also shows the connection status and the last raw JSON received, for debugging. | ✅ Working |
| **Data History** | `Views/DataHistoryView.swift` | A list of collected readings. Tapping one opens its details. | Shows a sample reading for now |
| **Data Detail** | `Views/DataDetailView.swift` | Shows every value in one reading (location, measurements, weather) and has an **Upload Data** button that sends it to `POST /waterdata`, then shows the saved ID or the error. | ✅ Upload works |
| **Bluetooth Help** | `Views/BluetoothHelpView.swift` | Step-by-step connection instructions and a link to Apple's Bluetooth support page. | ✅ Working |
| **Account Settings** | `Views/AccountSettingsView.swift` | Account info, units (meters/feet), notifications, connected device, auto-connect, and **Log Out**. | Layout done. Values aren't saved yet. |

## Code structure

```
softwarePracticum/softwarePracticum/
├── softwarePracticumApp.swift   App entry point
├── ContentView.swift            Root view: Login flow, or the tab bar once logged in
├── Views/                       One file per screen, plus View+Platform.swift
│                                (helpers for modifiers that differ between iOS and macOS)
├── Model/
│   ├── BLEReceiver.swift        Bluetooth central: scans, connects, rebuilds the JSON
│   ├── BLEConstants.swift       Service/characteristic UUIDs and the end-of-message marker
│   └── Message.swift            The JSON payload sent over Bluetooth
└── Networking/
    ├── APIClient.swift          Generic GET/POST helpers and error messages
    └── WaterTestingService.swift  Swift versions of the backend's request/response types
```

## Bluetooth protocol

The app acts as a BLE **central** (`BLEReceiver`). The sensor station, or the test sender app, acts as a **peripheral**.

| | Value |
|---|---|
| Service UUID | `E20A39F4-73F5-4BC4-A12F-17D1AD07A961` |
| Characteristic UUID | `08590F7E-DB05-467E-8757-72F6FAEB13D4` (notify) |
| End-of-message marker | The 3 bytes `EOM` (UTF-8) |
| Date format | ISO 8601 |

**How a reading is sent:**

1. The app scans for the service UUID and connects to the **first** station it finds.
2. It subscribes to notifications on the characteristic.
3. The sender encodes one `Message` as JSON and splits it into chunks that fit in a BLE packet.
4. The app adds each chunk to a buffer. When the `EOM` packet arrives, it decodes the buffer as one `Message` and shows it.
5. If the connection drops, the buffer is cleared and the app starts scanning again automatically.

> ⚠️ `BLEConstants.swift` and `Message.swift` **must be identical** in this app and in the sender. If you change a field or UUID, change it in both.

Example payload:

```json
{
  "title": "Reading #1",
  "body": "Randomized test data",
  "sentAt": "2026-12-16T15:30:00Z",
  "source": "dealLake",
  "station": "Station 2",
  "conductivity": 450,
  "waterTemperature": 18.5,
  "dissolvedOxygen": 8.2,
  "saturationDO": 92,
  "ph": 7.4,
  "turbidity": 3.1,
  "fieldMembers": "Test User"
}
```

## Keeping the app in sync with the backend

`Networking/WaterTestingService.swift` mirrors `Backend/model/waterdata.py`:

- The raw values of the `Waterbody` and `WeatherConditions` enums **must exactly match** the backend's enums, or uploads fail with `422`.
- `Reading` encodes optional tests as a number or `"N/A"`, like the backend's `OptionalReading`.
- If a field changes in the backend model, update `WaterdataCreate` here in the same pull request.

## Known gaps and next steps

- **Readings received over Bluetooth aren't uploaded yet.** `Message` uses slightly different fields from `WaterdataCreate` (for example, `source` is `"dealLake"` rather than `"Deal Lake"`). We need a conversion from `Message` to `WaterdataCreate`.
- **The backend now accepts `sampledAt`, `latitude`, `longitude` and `deviceId`, and fills in the weather automatically**, but `WaterdataCreate` in the app doesn't have these fields yet. Add them (time from `Message.sentAt` or the phone clock, location from Core Location). Then the weather pickers can become optional, because the backend's weather fields are optional now.
- **Login and registration aren't connected to the backend.** The app uses phone numbers but the backend uses email and password, so the team needs to pick one.
- **Data History uses a sample reading** instead of real stored data. `GET /waterdata` is ready on the backend.
- **Received readings are kept only in memory**, so they're lost when the app closes.
- The Help screen mentions a "Scan for Devices" button and a device list. The app currently scans and connects automatically, so either update the text or add that UI.
- **Turbidity units:** the Devices screen labels turbidity as NTU, but the field data is Secchi depth in feet (see `Backend/seed.py`). The team should confirm which is correct.
