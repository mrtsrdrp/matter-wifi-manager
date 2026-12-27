# Matter WiFi Manager

Version 0.3.0 is a development build. The sidebar panel and migration code have not yet been verified on live hardware. Use an isolated test instance before deploying. Use the integration cogwheel to set the default recovery window or enable read-only mode for that system. Open Matter WiFi in the sidebar for devices and live readings. Refresh the panel after changing settings. Systems without a manager entry are read-only.

## Using the sidebar

Install the matter_wifi_manager folder under custom_components, restart HA and add Matter WiFi Manager once if needed. Open **Matter WiFi** as an administrator. Choose a loaded Matter system, then a Wi-Fi node. The selected system shows its integration title plus the current fabric label reported by the selected device, when available. Open system settings jumps to the selected Home Assistant Matter entry in a new tab. The entry title and the device-reported fabric label are separate names. After editing a title in Home Assistant, use Reload systems. Refresh reads the current network from the device. Available diagnostics depend on the node. Only native root Wi-Fi endpoints are listed.

Change Wi-Fi accepts a different SSID and an 8–63 character printable ASCII passphrase. Choose the recovery window, review the system, node and target SSID, then explicitly confirm. Cancel before applying to leave the device alone. No scanning or same-SSID password rotation in this version.

## Before testing writes

Use HTTPS and a trusted Matter Server connection. Credentials travel through HA and Matter Server. Avoid debug request logs and untrusted networks. The integration does not save credentials in config entries. Keep both networks powered, with Matter connectivity to the controller, and stay near the device. Use a noncritical test device.

Writes target schema 11 with one saved connected network and supported commissioning commands. A single-slot device must remove its previous network during the fail-safe. Devices with spare capacity keep the previous entry. The manager commits only after a live read confirms the new SSID and success status. Do not retry after an interruption until the recovery window has expired and the actual connection has been checked. Firmware recovery is not assured.

## Tests

Run check_ha.py inside a network-isolated HA container with this repository mounted read-only. The Python suite simulates Matter operations. test_panel.cjs checks handlers against a minimal simulated DOM. Browser rendering and real-device commissioning require separate testing.

## Wi-Fi change history (0.3.0)

The admin panel offers Selected device and All systems and devices views of the same 100 most recent confirmed attempts. Select an entry to expand its command statuses. Matching uses HA Matter entry ID and node ID. History starts after installation. No previous attempts are imported.

- **Running** means HA has started processing the submitted change.
- **Success** requires an acknowledged commit and a fresh connected target SSID read with successful networking status.
- **Failed** indicates a failure before changes, explicit device rejection, or a later observation of the original network after the recovery window. A rejection alone does not establish recovery.
- **Unconfirmed** covers missing evidence, a lost response or interruption. Reload device details after the recovery window to record a later connected network. A later observation cannot establish whether a power cycle was required or exactly when recovery occurred.

The local HA store contains network names, system and user identifiers, timestamps, requested duration and selected command results. Protect HA backups accordingly. Passwords, command payloads and raw replies are excluded. History is capped globally. Command details for a running change may be lost on restart.

Keep the device powered through the recovery window. If access remains unavailable, check other controllers and try a single normal power cycle when appropriate for the device. Factory reset is a last resort. Check manufacturer instructions first and expect to repair pairings and automations.
