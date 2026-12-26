from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import UnitOfTemperature
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import DOMAIN, CONF_NAME


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    cfg = {**entry.data, **entry.options}
    name = cfg[CONF_NAME]
    async_add_entities(
        [
            OverheatNumber(hass, entry.entry_id, name, "overheat", "Overheating", 0.0, 5.0),
            OverheatNumber(hass, entry.entry_id, name, "overheat_boost", "Boost overheating", 0.0, 5.0),
        ]
    )


class OverheatNumber(NumberEntity, RestoreEntity):
    """UI-ról állítható overheating érték."""

    _attr_has_entity_name = True
    _attr_native_unit_of_measurement = UnitOfTemperature.CELSIUS
    _attr_native_step = 0.1
    _attr_mode = NumberMode.BOX

    def __init__(
        self,
        hass: HomeAssistant,
        entry_id: str,
        device_name: str,
        key: str,
        friendly_name: str,
        min_val: float,
        max_val: float,
    ) -> None:
        self.hass = hass
        self._entry_id = entry_id
        self._key = key
        self._attr_unique_id = f"{entry_id}_{key}"
        self._attr_name = friendly_name
        self._attr_native_min_value = min_val
        self._attr_native_max_value = max_val
        self._attr_device_info = {
            "identifiers": {(DOMAIN, entry_id)},
            "name": device_name,
        }

    @property
    def native_value(self) -> float:
        return float(self.hass.data[DOMAIN][self._entry_id][self._key])

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        if (last_state := await self.async_get_last_state()) is not None:
            try:
                val = float(last_state.state)
                self.hass.data[DOMAIN][self._entry_id][self._key] = val
            except (ValueError, TypeError):
                pass

    async def async_set_native_value(self, value: float) -> None:
        self.hass.data[DOMAIN][self._entry_id][self._key] = float(value)
        self.async_write_ha_state()
        for cb in self.hass.data[DOMAIN][self._entry_id]["callbacks"]:
            cb()