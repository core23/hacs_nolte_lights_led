"""Light platform for Nolte Kitchen Lights BLE."""

from __future__ import annotations

import logging
from typing import Any, ClassVar

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_COLOR_TEMP_KELVIN,
    ColorMode,
    LightEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_MAC, CONF_NAME, STATE_OFF, STATE_ON
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.restore_state import RestoreEntity

from .const import DOMAIN
from .nolte_kitchen_lights import NolteKitchenLightsInstance

LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([KitchenLight(entry, hass)])


class KitchenLight(LightEntity, RestoreEntity):
    _attr_color_mode = ColorMode.COLOR_TEMP
    _attr_supported_color_modes: ClassVar[set[ColorMode]] = {ColorMode.COLOR_TEMP}
    _attr_min_color_temp_kelvin = 2000
    _attr_max_color_temp_kelvin = 6500
    _attr_has_entity_name = True
    _attr_name = None
    _attr_should_poll = False
    _attr_assumed_state = True

    def __init__(self, entry: ConfigEntry, hass: HomeAssistant) -> None:
        mac: str = entry.data[CONF_MAC]
        self._light = NolteKitchenLightsInstance(
            mac,
            hass,
            self._attr_min_color_temp_kelvin,
            self._attr_max_color_temp_kelvin,
        )
        self._attr_unique_id = entry.entry_id
        self._attr_device_info = DeviceInfo(
            connections={(CONNECTION_BLUETOOTH, mac)},
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.data[CONF_NAME],
            manufacturer="Nolte",
            model="LED-Emotion-Bluetooth-Modul",
        )
        self._state: bool | None = None
        self._brightness: int | None = None
        self._color_temp_kelvin: int | None = None

    @property
    def brightness(self) -> int | None:
        return self._brightness

    @property
    def color_temp_kelvin(self) -> int | None:
        return self._color_temp_kelvin

    @property
    def is_on(self) -> bool | None:
        return self._state

    async def async_added_to_hass(self) -> None:
        if (last := await self.async_get_last_state()) is not None:
            self._light.restore(
                last.state == STATE_ON if last.state in (STATE_ON, STATE_OFF) else None,
                last.attributes.get(ATTR_BRIGHTNESS),
                last.attributes.get(ATTR_COLOR_TEMP_KELVIN),
            )
        self._sync_state()

    def _sync_state(self) -> None:
        self._state = self._light.is_on
        self._brightness = self._light.brightness
        self._color_temp_kelvin = self._light.color_temp_kelvin
        self.async_write_ha_state()

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self._light.turn_on(
            kwargs.get(ATTR_BRIGHTNESS), kwargs.get(ATTR_COLOR_TEMP_KELVIN)
        )
        self._sync_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._light.turn_off()
        self._sync_state()

    async def async_will_remove_from_hass(self) -> None:
        await self._light.disconnect()
