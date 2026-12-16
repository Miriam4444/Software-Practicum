# ReceiverApp (test tool)

A minimal standalone iOS app for testing the Bluetooth link on its own, without the rest of the Water Station app. It connects to a BLE sender, rebuilds the chunked JSON, and shows each message it receives.

This is a **development tool**, not part of the shipped app. The real receiver code lives in `softwarePracticum/softwarePracticum/Model/BLEReceiver.swift`.

## Use it to

- Check that a sender (the test sender app or a real station) is advertising and sending correctly
- Debug the BLE protocol without logging into the main app

## Running

1. Open `ReceiverApp.xcodeproj` in Xcode.
2. Run on a **real iPhone** (the Simulator has no Bluetooth) and allow Bluetooth access.
3. Start the sender on a second device. The receiver connects automatically and lists incoming messages.

## Protocol

Same as the main app. See the [Bluetooth protocol section](../../softwarePracticum/README.md#bluetooth-protocol). `BLEConstants.swift` and `Message.swift` must match the sender **and** the main app.

> **Note:** this copy of `BLEReceiver.swift` is older than the main app's. If you fix a protocol bug, fix it in the main app first.
