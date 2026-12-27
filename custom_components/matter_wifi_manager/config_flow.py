"""Setup and per-system preferences."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from . import DOMAIN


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
        return Preferences()


class Preferences(config_entries.OptionsFlow):
    async def async_step_init(self, user_input=None):
        options = self.config_entry.options
        if user_input is not None:
            return self.async_create_entry(title="", data={**options, **user_input})
        return self.async_show_form(step_id="init", data_schema=vol.Schema({
            vol.Required("read_only", default=options.get("read_only", True)): bool,
            vol.Required("trusted_lan", default=options.get("trusted_lan", False)): bool,
            vol.Required("mask", default=options.get("mask", True)): bool,
            vol.Required("days", default=str(options.get("days", 30))): vol.In({
                str(n): f"{n} days" for n in (7, 30, 90)
            }),
            vol.Required("seconds", default=str(options.get("seconds", 180))): vol.In({
                str(n): f"{n} s" for n in (90, 120, 180, 240, 300)
            }),
        }))
