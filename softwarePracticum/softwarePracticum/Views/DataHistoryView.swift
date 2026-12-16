//
//  DataHistoryView.swift
//  softwarePracticum
//

import SwiftUI

struct DataHistoryView: View {
    @EnvironmentObject private var ble: BLEReceiver

    var body: some View {
        // TODO: Also load stored readings from GET /waterdata and show an uploaded/not-uploaded
        // icon on each row ("checkmark.icloud.fill" / "icloud.slash").
        List {
            Section("Latest") {
                if let latest = ble.messages.first {
                    NavigationLink {
                        LatestReadingView()
                    } label: {
                        Label {
                            VStack(alignment: .leading) {
                                Text("Latest reading").font(.headline)
                                Text("\(latest.station) · \(latest.sentAt.formatted(date: .omitted, time: .standard))")
                                    .font(.caption)
                                    .foregroundStyle(.secondary)
                            }
                        } icon: {
                            Image(systemName: "dot.radiowaves.left.and.right")
                        }
                    }
                } else {
                    Text("Waiting for the station…").foregroundStyle(.secondary)
                }
            }

            Section("From the station") {
                if ble.messages.isEmpty {
                    Text("No readings received yet. Connect on the Devices tab.")
                        .foregroundStyle(.secondary)
                }
                ForEach(Array(ble.messages.enumerated()), id: \.offset) { _, m in
                    if let reading = WaterdataCreate(message: m) {
                        NavigationLink {
                            DataDetailView(reading: reading)
                        } label: {
                            VStack(alignment: .leading) {
                                Text(m.title).font(.headline)
                                Text("\(m.station) · \(m.sentAt.formatted(date: .abbreviated, time: .shortened))")
                                    .font(.caption)
                                    .foregroundStyle(.secondary)
                            }
                        }
                    } else {
                        Text("\(m.title): unknown waterbody \"\(m.source)\"")
                            .foregroundStyle(.secondary)
                    }
                }
            }

            Section("Test") {
                NavigationLink("Sample Reading (test upload)") {
                    DataDetailView(reading: .sample)
                }
            }
        }
        .navigationTitle("Data History")
    }
}

/// Always shows the newest Bluetooth reading, and switches to the next one as soon as it arrives.
struct LatestReadingView: View {
    @EnvironmentObject private var ble: BLEReceiver

    var body: some View {
        if let m = ble.messages.first, let reading = WaterdataCreate(message: m) {
            DataDetailView(reading: reading)
                .id(m.sentAt)   // new reading -> fresh screen, so the old upload status is cleared
        } else if let m = ble.messages.first {
            Text("\(m.title): unknown waterbody \"\(m.source)\"")
                .foregroundStyle(.secondary)
        } else {
            Text("Waiting for the station…")
                .foregroundStyle(.secondary)
        }
    }
}

#Preview {
    NavigationStack {
        DataHistoryView()
    }
    .environmentObject(BLEReceiver())
}
