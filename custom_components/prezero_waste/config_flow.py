import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import callback
from .const import DOMAIN, CONF_URL, CONF_REGION, CONF_SCAN_INTERVAL, DEFAULT_REGION, DEFAULT_SCAN_INTERVAL

class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        errors = {}
        if user_input is not None:
            url = user_input[CONF_URL].strip()
            if not url.lower().startswith(("https://", "http://")):
                errors["base"] = "invalid_url"
            else:
                await self.async_set_unique_id(f"{url}|{user_input[CONF_REGION]}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=f"PreZero — rejon {user_input[CONF_REGION]}", data=user_input)
        schema = vol.Schema({
            vol.Required(CONF_URL): str,
            vol.Required(CONF_REGION, default=DEFAULT_REGION): vol.Coerce(int),
            vol.Optional(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): vol.All(vol.Coerce(int), vol.Range(min=1, max=168)),
        })
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        return PreZeroOptionsFlow(config_entry)

class PreZeroOptionsFlow(config_entries.OptionsFlow):
    def __init__(self, config_entry):
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)
        schema = vol.Schema({
            vol.Optional(CONF_SCAN_INTERVAL, default=self.config_entry.options.get(CONF_SCAN_INTERVAL, self.config_entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL))): vol.All(vol.Coerce(int), vol.Range(min=1, max=168))
        })
        return self.async_show_form(step_id="init", data_schema=schema)
