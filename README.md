# Matter WiFi Manager

0.1.0 development preview for Home Assistant. Read-only device diagnostics. No Wi-Fi migration yet.

For a test installation copy custom_components/matter_wifi_manager under the HA config directory's custom_components folder and restart Home Assistant. Add Matter WiFi Manager via Settings → Devices & services, select the existing Matter integration, then choose Configure to run a fresh check. Reopen to refresh. Remove the entry to stop using it.

Requires a Matter config entry with a url field and a compatible Matter Server WebSocket API. Uses the existing controller. No hardcoded addresses or Docker access. Only root endpoint Wi-Fi nodes identified by the cached feature map are included. Offline nodes are skipped for live reads. Unknown means the connected SSID could not be determined. Special characters may appear as Unicode codes. A timeout can truncate results.

The report displays network names. Redact screenshots before sharing. No password input or persistent SSID history. No network scans, changes, or pairing operations.

## Release checklist

Run HACS validation and hassfest. Test configuration and live reads on HA OS and Container before publishing. Offline tests cover the protocol adapter only.
