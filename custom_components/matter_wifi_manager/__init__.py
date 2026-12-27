"""Matter WiFi Manager."""
import asyncio

from homeassistant.helpers.aiohttp_client import async_get_clientsession

DOMAIN = "matter_wifi_manager"


async def async_setup_entry(hass, entry):
    from .panel import setup_panel
    await setup_panel(hass, entry)
    return True


async def async_unload_entry(hass, entry):
    from homeassistant.components import frontend
    from .panel import PATH
    state = hass.data[DOMAIN]
    if state["lock"].locked():
        return False
    state["entries"].discard(entry.entry_id)
    if not state["entries"]:
        frontend.async_remove_panel(hass, PATH)
    return True


async def inspect_server(hass, url):
    from .client import inspect_nodes

    async with asyncio.timeout(60):
        session = async_get_clientsession(hass)
        async with session.ws_connect(url, max_msg_size=32*1024*1024) as ws:
            greeting = await ws.receive_json()
            if "schema_version" not in greeting:
                raise ValueError("Unexpected server")
            return await inspect_nodes(ws)
