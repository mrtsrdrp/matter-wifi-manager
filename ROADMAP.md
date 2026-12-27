# v0.4.1 · Device Wi-Fi survey

- Ask the selected Matter node to run ScanNetworks. Check command support, report busy or unsupported states and keep manual SSID entry available. Never remove a network to scan. Coordinate with pending changes and any required fail-safe.
- Offer one scan, a short timed survey and manual rescan or stop. Serialize scans and show actual elapsed time and sample counts. A slow scan may exceed the requested interval.
- Group results by exact SSID bytes and list each BSSID separately with reported band, channel, security and RSSI in dBm. Keep missing radio identifiers distinct from verified ones. Show minimum, arithmetic mean, maximum and last RSSI per radio, plus sightings per completed scan. Exclude missing samples. Flag sparse data and fluctuations. Signal alone cannot establish connection health.
- Select a radio row to fill the SSID and remember the preferred BSSID for comparison. ConnectNetwork accepts a Wi-Fi SSID. It cannot pin a mesh radio. After connection show the reported BSSID alongside the preference. A mismatch alone does not mean migration failed.
- Keep nearby network data in memory for the active survey only. Clear on device switch. Test duplicate SSIDs, hidden names, single samples, missing values, cancellation, command errors and reconnection to another radio.

Reference: [Matter Core 1.2, Network Commissioning §11.8](https://csa-iot.org/wp-content/uploads/2023/10/Matter-1.2-Core-Specification.pdf).
