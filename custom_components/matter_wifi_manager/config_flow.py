"""On-demand diagnostics through Configure."""
import aiohttp
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from . import DOMAIN, inspect_server


def servers(hass):
    return {entry.entry_id: entry for entry in hass.config_entries.async_entries("matter")
            if entry.data.get("url")}


class ManagerFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        choices = servers(self.hass)
        if not choices:
            return self.async_abort(reason="missing")
        if user_input:
            key = user_input["server"]
            await self.async_set_unique_id(key)
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=choices[key].title, data={"server": key})
        return self.async_show_form(step_id="user", data_schema=vol.Schema({
            vol.Required("server"): vol.In({k: v.title for k, v in choices.items()})
        }))

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return Diagnostics()


class Diagnostics(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data={})
        source = servers(self.hass).get(self.config_entry.data["server"])
        if source is None:
            return self.async_abort(reason="missing")
        try:
            rows = await inspect_server(self.hass, source.data["url"])
        except (aiohttp.ClientError, TimeoutError, ValueError, TypeError, KeyError, AttributeError, OSError):
            return self.async_abort(reason="failed")
        lines = []
        for row in rows:
            name = row["ssid"] or ""
            escaped = "".join(c if c.isalnum() or c in " _-" else f"U+{ord(c):04X}" for c in name)
            lines.append(f"Node {row['node']} — {row['status']} {escaped}")
        return self.async_show_form(step_id="init", data_schema=vol.Schema({}),
            description_placeholders={"report": "\n\n".join(lines) or "No supported Wi-Fi nodes found."})
