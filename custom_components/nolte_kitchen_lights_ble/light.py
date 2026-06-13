"""Light platform for Nolte Kitchen Lights BLE."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.components.light import (
    ATTR_BRIGHTNESS,
    ATTR_COLOR_TEMP_KELVIN,
    ColorMode,
    LightEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_MAC, CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .nolte_kitchen_lights import NolteKitchenLightsInstance

LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    async_add_entities([KitchenLight(entry, hass)])


class KitchenLight(LightEntity):
    _attr_color_mode = ColorMode.COLOR_TEMP
    _attr_supported_color_modes = {ColorMode.COLOR_TEMP}
    _attr_min_color_temp_kelvin = 2000
    _attr_max_color_temp_kelvin = 6500
    _attr_has_entity_name = True
    _attr_name = None

    def __init__(self, entry: ConfigEntry, hass: HomeAssistant) -> None:
        mac: str = entry.data[CONF_MAC]
        self._light = NolteKitchenLightsInstance(
            mac,
            hass,
            self._attr_min_color_temp_kelvin,
            self._attr_max_color_temp_kelvin,
        )
        self._attr_unique_id = f"nolte_kitchen_light_{mac.replace(':', '_').lower()}"
        self._attr_device_info = DeviceInfo(
            connections={(CONNECTION_BLUETOOTH, mac)},
            identifiers={(DOMAIN, mac)},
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

    async def async_turn_on(self, **kwargs: Any) -> None:
        if ATTR_BRIGHTNESS in kwargs:
            self._brightness = kwargs[ATTR_BRIGHTNESS]
        if ATTR_COLOR_TEMP_KELVIN in kwargs:
            self._color_temp_kelvin = kwargs[ATTR_COLOR_TEMP_KELVIN]
        await self._light.turn_on(self._brightness, self._color_temp_kelvin)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self._light.turn_off()

    async def async_will_remove_from_hass(self) -> None:
        await self._light.disconnect()

    async def async_update(self) -> None:
        self._state = self._light.is_on
        self._brightness = self._light.brightness
        self._color_temp_kelvin = self._light.color_temp_kelvin
