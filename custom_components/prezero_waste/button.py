from homeassistant.components.button import ButtonEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN

async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([RefreshButton(hass.data[DOMAIN][entry.entry_id])])

class RefreshButton(CoordinatorEntity, ButtonEntity):
    _attr_name = "Odśwież harmonogram"
    _attr_unique_id = "prezero_waste_refresh"
    _attr_suggested_object_id = "prezero_waste_refresh"
    _attr_icon = "mdi:refresh"
    async def async_press(self):
        await self.coordinator.async_request_refresh()
