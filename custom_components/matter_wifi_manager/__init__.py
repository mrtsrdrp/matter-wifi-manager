"""Matter WiFi Manager."""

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
