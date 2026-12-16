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

#Preview {
    NavigationStack {
        DataHistoryView()
    }
    .environmentObject(BLEReceiver())
}
