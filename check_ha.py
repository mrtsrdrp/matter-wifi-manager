"""Offline smoke test for the exact HA runtime. No HA instance required."""
from inspect import signature
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock
import asyncio
import json
import unittest

from homeassistant.const import __version__
from homeassistant.config_entries import ConfigEntryState
from custom_components.matter_wifi_manager import config_flow, panel

async def smoke():
    print("Home Assistant", __version__)
    manifest = json.loads(Path("custom_components/matter_wifi_manager/manifest.json").read_text())
    print("Matter WiFi Manager", manifest["version"])
    assert manifest["version"] == "0.2.0"
    assert ConfigEntryState.LOADED.value == "loaded"
    hass = MagicMock()
    hass.data = {}
    hass.http.async_register_static_paths = AsyncMock()
    register = panel.async_register_panel
    panel.async_register_panel = AsyncMock()
    try:
        await panel.setup_panel(hass, MagicMock(entry_id="test"))
        args, kwargs = panel.async_register_panel.await_args
        signature(register).bind(*args, **kwargs)
        assert kwargs["require_admin"]
        hass.http.register_view.assert_called_once()
    finally:
        panel.async_register_panel = register
    print("Panel setup with mocked HA services passed")

if __name__ == "__main__":
    asyncio.run(smoke())
    unittest.main(module=None, argv=["checks", "test_client", "test_network"])
