# Matter WiFi Manager

I bought a Matter bulb, paired it, then realised it had joined the wrong Wi-Fi. I wanted to move it to my IoT network without setting it up all over again. That’s how this little Home Assistant project started.

Open **Matter WiFi** in the sidebar to see which network your device is on. You can also ask the bulb itself to scan the room. That’s handy when your phone has great reception but the bulb is tucked away in a corner.

Pick a result to fill in the network name. Nothing changes until you enter the password, review the details and confirm.

## Install it

You’ll need admin access to Home Assistant and a Wi-Fi device already paired with its **Matter** integration. Thread devices don’t use Wi-Fi.

**Home Assistant 2026.11 and newer**

1. Go to **Settings → Marketplace → Add from link** and paste `https://github.com/mrtsrdrp/matter-wifi-manager`.
2. Select **Add**, open **Matter WiFi Manager** and choose **Install**.
3. Choose your Matter system when prompted. If setup doesn't open, return to the Marketplace listing and press **Set up**.
4. Open **Matter WiFi** in the sidebar.

**Manual installation**

1. Open [GitHub Releases](https://github.com/mrtsrdrp/matter-wifi-manager/releases) and download the latest release ZIP. If you’re using the source ZIP, unzip it and open the folder inside.
2. Copy the entire `custom_components/matter_wifi_manager` folder into your Home Assistant configuration folder under `custom_components`. You should end up with `config/custom_components/matter_wifi_manager/manifest.json`.
3. Restart Home Assistant. Go to **Settings → Devices & services → Add integration** and search for **Matter WiFi Manager**.
4. Choose your Matter system and open **Matter WiFi** in the sidebar.

## Before you switch networks

Read-only mode is on by default. You can scan and look around first. To make changes, click **Manager settings** beside **Change Wi-Fi**, open the gear, turn off **Read-only mode** and submit. Back in the panel, click **Recheck settings**. Your scan results and network selection stay in place.

Use HTTPS if you can. If you open Home Assistant directly by private IP over HTTP, you can opt into **Trusted LAN mode** in the same menu. This doesn’t switch off read-only mode. Your password can travel unencrypted, so only use it on a network you trust.

**Start with something you can reach.** Keep both networks running. During testing I had to power-cycle my bulb after a failed switch. Some devices may need a reset and pairing again.

## Who made it?

I built this with ChatGPT. I tried things on a real MOES bulb, shared the results, and decided what needed changing. ChatGPT helped write the code, tests and docs. There’s no AI service involved when you use the integration.

[Technical guide for tinkerers](TECHNICAL.md) · [Release notes and downloads](https://github.com/mrtsrdrp/matter-wifi-manager/releases) · [Report a problem](https://github.com/mrtsrdrp/matter-wifi-manager/issues)
