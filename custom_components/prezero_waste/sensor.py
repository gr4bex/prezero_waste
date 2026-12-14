from datetime import date
from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.helpers.entity import EntityCategory
from .const import DOMAIN

FRACTIONS = {
    "mixed":"Odpady zmieszane","plastic":"Metale i tworzywa","paper":"Papier",
    "glass":"Szkło","bio":"Bio","ash":"Popiół","bulky":"Gabaryty"
}
def _events(coordinator):
    today = date.today().isoformat()
    return [e for e in (coordinator.data or {}).get("events", []) if e["date"] >= today]

async def async_setup_entry(hass, entry, async_add_entities):
    c = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([NextPickup(c), Upcoming(c)] + [FractionSensor(c, key, label) for key,label in FRACTIONS.items()])

class Base(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True
    def __init__(self, c):
        super().__init__(c)

class NextPickup(Base):
    _attr_name = "Najbliższy odbiór"
    _attr_unique_id = "prezero_waste_next_pickup"
    _attr_suggested_object_id = "prezero_waste_next_pickup"
    _attr_icon = "mdi:truck-fast"
    @property
    def native_value(self):
        e = _events(self.coordinator)
        return e[0]["date"] if e else "Brak danych"
    @property
    def extra_state_attributes(self):
        e = _events(self.coordinator)
        return {"fraction": e[0]["fraction"] if e else None, "upcoming": e[:20]}

class Upcoming(Base):
    _attr_name = "Kolejne odbiory"
    _attr_unique_id = "prezero_waste_upcoming"
    _attr_suggested_object_id = "prezero_waste_upcoming"
    _attr_icon = "mdi:calendar-clock"
    @property
    def native_value(self):
        return len(_events(self.coordinator))
    @property
    def extra_state_attributes(self):
        return {"events": _events(self.coordinator)[:60], "region": (self.coordinator.data or {}).get("region")}

class FractionSensor(Base):
    def __init__(self,c,key,label):
        super().__init__(c); self.key=key
        self._attr_name=label
        self._attr_unique_id=f"prezero_waste_{key}"
        self._attr_suggested_object_id=f"prezero_waste_{key}"
        self._attr_icon="mdi:recycle"
    @property
    def _upcoming(self):
        return [e for e in _events(self.coordinator) if e["fraction"] == self.key]
    @property
    def native_value(self):
        return self._upcoming[0]["date"] if self._upcoming else "Brak terminu"
    @property
    def extra_state_attributes(self):
        dates=[e["date"] for e in self._upcoming]
        next_date=date.fromisoformat(dates[0]) if dates else None
        days=(next_date-date.today()).days if next_date else None
        return {"next_date":dates[0] if dates else None,"days_remaining":days,
                "is_today":days==0,"is_tomorrow":days==1,"upcoming_dates":dates[:30],
                "fraction":self.key}
