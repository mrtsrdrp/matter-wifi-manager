# v0.4.1 · Device Wi-Fi survey

Implemented single and timed device scans, per-radio statistics and SSID selection in Home Assistant. Selection copies only the SSID. It does not record a preferred radio or affect the password.

## Hardware checks remaining

- Confirm standalone ScanNetworks support on commissioned devices. Keep manual entry available when firmware declines.
- Compare repeated scans against device-reported radio and signal data. Check hidden networks, shared names, slow replies and device switches during scans.
- Check keyboard and touch selection in Home Assistant and the Companion app.

Reference: [Matter Core 1.2, Network Commissioning §11.8](https://csa-iot.org/wp-content/uploads/2023/10/Matter-1.2-Core-Specification.pdf).
