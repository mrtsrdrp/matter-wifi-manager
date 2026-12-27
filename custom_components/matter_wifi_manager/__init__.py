"""Matter WiFi Manager."""
import asyncio

from homeassistant.helpers.aiohttp_client import async_get_clientsession

DOMAIN = "matter_wifi_manager"


async def async_setup_entry(hass, entry):
    return True


async def async_unload_entry(hass, entry):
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
