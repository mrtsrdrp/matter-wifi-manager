# Matter WiFi Manager for tinkerers

[Quick start](README.md) · [Releases](https://github.com/mrtsrdrp/matter-wifi-manager/releases)

The admin panel calls the integration over the authenticated Home Assistant HTTP API. The backend reads the server URL from the selected Matter config entry and uses its WebSocket API. Node IDs are scoped to a system. The panel loads current attributes from endpoint 0.

## Using the sidebar

Install the matter_wifi_manager folder under custom_components, restart HA and add Matter WiFi Manager once if needed. Open **Matter WiFi** as an administrator. Choose a loaded Matter system, then a Wi-Fi node. The selected system shows its integration title plus the current fabric label reported by the selected device, when available. Open system settings jumps to the selected Home Assistant Matter entry in a new tab. The entry title and the device-reported fabric label are separate names. After editing a title in Home Assistant, use Reload systems. Refresh reads the current network from the device. Available diagnostics depend on the node. Only native root Wi-Fi endpoints are listed.

Change Wi-Fi accepts a different SSID and an 8–63 character printable ASCII passphrase. Choose the recovery window, review the system, node and target SSID, then explicitly confirm. Cancel before applying to leave the device alone. Same-SSID password rotation is unavailable.

## Finding a network

In Nearby Wi-Fi select **Scan nearby Wi-Fi**. The selected Matter device scans from its own position. Click a result in Home Assistant to fill only the SSID. Your password field stays unchanged. Check it before reviewing the change. You can also type a name directly.

Choose a single scan or a 5, 10 or 20 second survey. Stop waits for the current request. A slow device can exceed the requested interval. Repeat scans accumulate until you clear results, refresh details, switch devices or leave the panel. Each BSSID has its own row showing band, channel, latest signal, sightings and minimum, mean and maximum RSSI in dBm. Less negative readings indicate stronger reception. One sample cannot show stability. Unknown radios are shown for one round only. Choosing a row does not lock the device to a radio.

Administrators can scan in read-only mode on schema 11 devices advertising ScanNetworks outside recovery. Credential submission retains separate transport and write checks. The integration sends no password or commissioning changes for a scan. If firmware rejects standalone scans, use manual entry. Nearby results stay out of migration history.

## Before testing writes

By default writes require HTTPS to HA (including correctly configured trusted proxies) and a trusted Matter Server connection. Use WSS for remote servers. Plain WS is allowed on numeric loopback addresses, exact `localhost` (connected as `127.0.0.1`) or the managed core-matter-server host with use_addon enabled. Redirected sessions cannot write. Trusted LAN mode adds the exceptions below. Credentials travel through HA and Matter Server. Avoid debug request logs and untrusted networks. The integration does not save credentials in config entries. Keep both networks powered, with Matter connectivity to the controller, and stay near the device. Use a noncritical test device.

Writes target schema 11 with one active network and supported commissioning commands. A single-slot device must remove its previous network during the fail-safe. Devices with spare capacity keep the previous entry. When multiple slots are full, choose an existing saved SSID and confirm replacing its credentials. No unrelated saved entry is evicted. The manager commits only after a live read confirms the new SSID and success status. Do not retry after an interruption until the recovery window has expired and the actual connection has been checked. Firmware recovery is not assured.

## Tests

Run check_ha.py inside a network-isolated HA container with this repository mounted read-only. The Python suite simulates Matter operations. test_panel.cjs checks handlers against a minimal simulated DOM. Browser rendering and real-device commissioning require separate testing.

## Wi-Fi change history

The admin panel offers named device filters for the active system and an All systems and devices view of the same 100 most recent confirmed attempts. Select an entry to expand its command statuses. Matching uses HA Matter entry ID and node ID. History starts after installation. No previous attempts are imported.

- **Running** means HA has started processing the submitted change.
- **Success** requires an acknowledged commit and a fresh connected target SSID read with successful networking status.
- **Failed** indicates a failure before changes, explicit device rejection, or a later observation of the original network after the recovery window. A rejection alone does not establish recovery.
- **Unconfirmed** covers missing evidence, a lost response or interruption. Reload device details after the recovery window to record a later connected network. A later observation cannot establish whether a power cycle was required or exactly when recovery occurred.

The local HA store contains network names, system and user identifiers, timestamps, requested duration and selected command results. Protect HA backups accordingly. Passwords, command payloads and raw replies are excluded. History is capped globally. History SSIDs are hidden by default in responses, still stored locally. Set retention to 7, 30 (default) or 90 days. Cleanup runs on history reads while idle and before changes. Clear selected system history removes completed attempts from the active store only. Pending recoveries remain protected until a fresh connected read after expiry or verified success. Reconciliation only attributes observations within one hour after expiry. Interrupted commands may have unknown outcomes.

Keep the device powered through the recovery window. If access remains unavailable, check other controllers and try a single normal power cycle when appropriate for the device. Factory reset is a last resort. Check manufacturer instructions first and expect to repair pairings and automations.

## Trusted LAN mode

The option is per Matter system and off by default. Read-only mode takes precedence. The server checks transport again on submission and requires the panel to acknowledge the LAN exception.

- For direct HTTP, use the Home Assistant host’s numeric private IP. The request peer must be local and match the reported client. The host must match the local socket address. Forwarding headers and public addresses are rejected. Reverse proxies should use HTTPS with correctly configured trusted proxies.
- For plain WS to Matter Server, use a literal private IP. Accepted LAN ranges are RFC 1918 IPv4, IPv6 ULA and loopback. DNS aliases do not qualify. WSS remains preferable.
- Private addressing cannot establish who controls the network. Avoid shared networks, port forwarding and proxies that hide client addresses. HTTP can expose both credentials and the HA session.

## What happens during a change

The server serializes operations and reads the device again before arming the fail-safe. It checks slot count, connected SSID, supported commands and timing. For single-slot hardware it checkpoints before removing the old network. It sends AddOrUpdateWiFiNetwork and ConnectNetwork, polls Networks (0/49/1) and LastNetworkingStatus (0/49/5), then sends CommissioningComplete and reads again. A timeout alone cannot prove rollback.

The diagnostic scan uses ScanNetworks without arming a fail-safe. Scan results are kept in panel memory. The selected SSID alone goes into the form. Mesh roaming remains up to the device.
