"""BLE client for Nolte Kitchen Lights."""

from __future__ import annotations

import asyncio
import logging

from bleak import BleakClient, BleakError
from bleak_retry_connector import establish_connection

from homeassistant.components import bluetooth
from homeassistant.core import HomeAssistant

SERVICE_UUID = "0000cc02-0000-1000-8000-00805f9b34fb"
WRITE_UUID = "0000ee03-0000-1000-8000-00805f9b34fb"
COMMAND_UUID = "0000ee02-0000-1000-8000-00805f9b34fb"
READ_UUID = "0000ee01-0000-1000-8000-00805f9b34fb"

LOGGER = logging.getLogger(__name__)


class NolteKitchenLightsInstance:
    def __init__(self, mac: str, hass: HomeAssistant, kelvin_min: int, kelvin_max: int) -> None:
        self._mac = mac
        self._hass = hass
        self._device = None
        self._client: BleakClient | None = None
        self._is_on: bool | None = None
        self._brightness: int = 254
        self._kelvin_min = kelvin_min
        self._kelvin_max = kelvin_max
        self._color_temp_kelvin: int = (kelvin_min + kelvin_max) // 2
        self._is_initialized = False
        self._should_reconnect = True

        hass.async_create_task(self.reconnect())

    def _get_device(self) -> None:
        self._device = bluetooth.async_ble_device_from_address(
            self._hass, self._mac, connectable=True
        )

    async def init_lights(self) -> None:
        await self.connect()
        try:
            if self._client is None or self._client.services is None:
                return
            for service in self._client.services:
                if service.uuid == SERVICE_UUID:
                    for char in service.characteristics:
                        if char.uuid == READ_UUID:
                            await self._client.start_notify(char.uuid, self.on_start_notify)
                            await self._client.write_gatt_char(COMMAND_UUID, bytes.fromhex('73656c66'))
            self._is_initialized = True
        except BleakError as error:
            LOGGER.warning("Cannot init: %s", error)

    async def _send(self, data: bytes) -> bool:
        if self._is_initialized:
            await self.connect()
        else:
            await self.init_lights()

        if self._client is not None and self._client.is_connected:
            await self._client.write_gatt_char(WRITE_UUID, data)
            return True
        return False

    @property
    def mac(self) -> str:
        return self._mac

    @property
    def is_on(self) -> bool | None:
        return self._is_on

    @property
    def brightness(self) -> int:
        return self._brightness

    @property
    def color_temp_kelvin(self) -> int:
        return self._color_temp_kelvin

    async def turn_on(self, brightness: int | None, color_temp_kelvin: int | None) -> None:
        if brightness is not None:
            self._brightness = brightness
        if color_temp_kelvin is not None:
            self._color_temp_kelvin = color_temp_kelvin
        if await self._send(self.get_command(self._brightness, self._color_temp_kelvin)):
            self._is_on = True

    async def turn_off(self) -> None:
        if await self._send(self.get_command(0, 0)):
            self._is_on = False

    async def connect(self) -> None:
        LOGGER.debug("Trying to connect ...")
        if self._client is not None and self._client.is_connected:
            LOGGER.debug("Already connected")
            return

        # Always look the device up again: the adapter or proxy that last saw it may have changed.
        self._get_device()
        if self._device is None:
            LOGGER.warning(
                "Cannot connect: %s not seen by Home Assistant Bluetooth (out of range, "
                "or connected to another client such as the phone app)",
                self._mac,
            )
            return

        try:
            self._client = await establish_connection(
                BleakClient,
                self._device,
                self._mac,
                disconnected_callback=self.on_disconnect,
                ble_device_callback=lambda: bluetooth.async_ble_device_from_address(
                    self._hass, self._mac, connectable=True
                )
                or self._device,
            )
            LOGGER.debug("Connected")
        except (BleakError, asyncio.TimeoutError) as error:
            self._client = None
            self._is_initialized = False
            LOGGER.warning("Cannot connect: %s", error)

    async def disconnect(self) -> None:
        self._should_reconnect = False
        if self._client is None:
            return
        if self._client.is_connected:
            try:
                await self._client.disconnect()
            except BleakError as error:
                LOGGER.warning("Cannot disconnect: %s", error)
        self._client = None

    async def reconnect(self) -> None:
        while self._should_reconnect and not self._is_initialized:
            await asyncio.sleep(10)
            if self._should_reconnect:
                await self.init_lights()

    def on_disconnect(self, client: BleakClient) -> None:
        LOGGER.debug("Disconnected")
        self._client = None
        self._is_initialized = False
        self._hass.async_create_task(self.reconnect())

    def on_start_notify(self, sender: object, data: bytearray) -> None:
        LOGGER.debug("Start notify done. Sender: %s data: %s", sender, data)

    def get_command(self, brightness: int, color_temp_kelvin: int) -> bytes:
        brightness = min(brightness, 254)
        warm_brightness = int(
            (1.0 - (float(color_temp_kelvin - self._kelvin_min) / float(self._kelvin_max - self._kelvin_min)))
            * 254.0
        )
        warm_white = int(((254 - warm_brightness) / 254.0) * brightness)
        cold_white = int((warm_brightness / 254.0) * brightness)
        return bytes.fromhex("0202") + warm_white.to_bytes(1, "big") + cold_white.to_bytes(1, "big")
