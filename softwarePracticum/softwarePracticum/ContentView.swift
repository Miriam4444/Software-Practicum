//
//  ContentView.swift
//  softwarePracticum
//
//  Created by Miriam Abecasis on 10/13/26.
//

import SwiftUI

/// Root view: shows the login flow until the user is logged in,
/// then the main tab interface. 
struct ContentView: View {
    @State private var isLoggedIn = false
    /// One Bluetooth receiver for the whole app, so every tab sees the same readings.
    @StateObject private var ble = BLEReceiver()

    var body: some View {
        if isLoggedIn {
            MainTabView(isLoggedIn: $isLoggedIn)
                .environmentObject(ble)
        } else {
            NavigationStack {
                LoginView(isLoggedIn: $isLoggedIn)
            }
        }
    }
}

#Preview {
    ContentView()
}
