"""Connection health sensor for Nolte Kitchen Lights BLE."""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([ConnectionSensor(entry)])


class ConnectionSensor(BinarySensorEntity):
    """On while the controller is connected and initialized; off while it cannot be reached."""

    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC
    _attr_has_entity_name = True
    _attr_translation_key = "connection"
    _attr_should_poll = False

    def __init__(self, entry: ConfigEntry) -> None:
        self._light = entry.runtime_data
        self._attr_unique_id = f"{entry.entry_id}_connection"
        self._attr_device_info = DeviceInfo(identifiers={(DOMAIN, entry.entry_id)})

    @property
    def is_on(self) -> bool:
        return self._light.connected

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            self._light.add_connection_listener(self.async_write_ha_state)
        )
