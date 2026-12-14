from datetime import date
from homeassistant.components.sensor import SensorEntity
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from .const import DOMAIN

FRACTIONS = {
    "mixed": "Zmieszane",
    "plastic": "Metale i tworzywa",
    "paper": "Papier",
    "glass": "Szkło",
    "bio": "Bio",
    "ash": "Popiół",
    "bulky": "Gabaryty i elektroodpady",
}

def _all_events(coordinator):
    return (coordinator.data or {}).get("events", [])

def _future_events(coordinator):
    today = date.today().isoformat()
    return [e for e in _all_events(coordinator) if e["date"] >= today]

async def async_setup_entry(hass, entry, async_add_entities):
    c = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([NextPickup(c), Upcoming(c)] + [
        FractionSensor(c, key, label) for key, label in FRACTIONS.items()
    ])

class Base(CoordinatorEntity, SensorEntity):
    _attr_has_entity_name = True
    def __init__(self, coordinator):
        super().__init__(coordinator)

class NextPickup(Base):
    _attr_name = "Najbliższy odbiór"
    _attr_unique_id = "prezero_waste_next_pickup"
    _attr_suggested_object_id = "prezero_waste_next_pickup"
    _attr_icon = "mdi:truck-fast"
    @property
    def native_value(self):
        events = _future_events(self.coordinator)
        return events[0]["date"] if events else "Brak przyszłych terminów"
    @property
    def extra_state_attributes(self):
        events = _future_events(self.coordinator)
        return {
            "fraction": events[0]["fraction"] if events else None,
            "upcoming": events[:30],
            "year": (self.coordinator.data or {}).get("year"),
            "region": (self.coordinator.data or {}).get("region"),
        }

class Upcoming(Base):
    _attr_name = "Wszystkie terminy"
    _attr_unique_id = "prezero_waste_upcoming"
    _attr_suggested_object_id = "prezero_waste_upcoming"
    _attr_icon = "mdi:calendar-clock"
    @property
    def native_value(self):
        return len(_all_events(self.coordinator))
    @property
    def extra_state_attributes(self):
        return {
            "events": _all_events(self.coordinator),
            "future_events": _future_events(self.coordinator),
            "year": (self.coordinator.data or {}).get("year"),
            "region": (self.coordinator.data or {}).get("region"),
        }

class FractionSensor(Base):
    def __init__(self, coordinator, key, label):
        super().__init__(coordinator)
        self.key = key
        self._attr_name = label
        self._attr_unique_id = f"prezero_waste_{key}"
        self._attr_suggested_object_id = f"prezero_waste_{key}"
        self._attr_icon = "mdi:recycle"

    @property
    def _all(self):
        return [e for e in _all_events(self.coordinator) if e["fraction"] == self.key]

    @property
    def _future(self):
        today = date.today().isoformat()
        return [e for e in self._all if e["date"] >= today]

    @property
    def native_value(self):
        # If this year's calendar has no future date for a fraction, retain its
        # last annual date in state instead of hiding the entire schedule.
        if self._future:
            return self._future[0]["date"]
        if self._all:
            return self._all[-1]["date"]
        return "Brak terminu w harmonogramie"

    @property
    def extra_state_attributes(self):
        dates = [e["date"] for e in self._all]
        future_dates = [e["date"] for e in self._future]
        next_date = date.fromisoformat(future_dates[0]) if future_dates else None
        days = (next_date - date.today()).days if next_date else None
        return {
            "next_date": future_dates[0] if future_dates else None,
            "days_remaining": days,
            "is_today": days == 0,
            "is_tomorrow": days == 1,
            "upcoming_dates": future_dates,
            "all_dates": dates,
            "fraction": self.key,
            "year": (self.coordinator.data or {}).get("year"),
        }
