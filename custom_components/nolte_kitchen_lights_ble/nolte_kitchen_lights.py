"""BLE client for Nolte Kitchen Lights."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable

from bleak import BleakClient, BleakError
from bleak_retry_connector import establish_connection
from homeassistant.components import bluetooth
from homeassistant.core import HomeAssistant, callback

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
        self._listeners: list[Callable[[], None]] = []
        self._should_reconnect = True
        self._lock = asyncio.Lock()
        self._reconnect_task: asyncio.Task | None = None
        self._failures = 0

        self._start_reconnect()

    @property
    def connected(self) -> bool:
        return self._is_initialized

    @callback
    def add_connection_listener(self, listener: Callable[[], None]) -> Callable[[], None]:
        self._listeners.append(listener)
        return lambda: self._listeners.remove(listener)

    def _set_initialized(self, value: bool) -> None:
        if value == self._is_initialized:
            return
        self._is_initialized = value
        for listener in list(self._listeners):
            listener()

    def _log_failure(self, message: str, *args: object) -> None:
        """Warn on the first failure of a series, then log repeats at debug to avoid spam."""
        self._failures += 1
        if self._failures == 1:
            LOGGER.warning("[%s] " + message + " (repeated failures are logged at debug level)", self._mac, *args)
        else:
            LOGGER.debug("[%s] " + message + " (failure #%d)", self._mac, *args, self._failures)

    def _log_recovered(self) -> None:
        if self._failures:
            LOGGER.info("[%s] Connection restored after %d failed attempt(s)", self._mac, self._failures)
            self._failures = 0

    def _start_reconnect(self) -> None:
        if self._reconnect_task is None or self._reconnect_task.done():
            self._reconnect_task = self._hass.async_create_background_task(
                self.reconnect(), f"nolte_kitchen_lights_ble reconnect {self._mac}"
            )

    def _get_device(self) -> None:
        self._device = bluetooth.async_ble_device_from_address(
            self._hass, self._mac, connectable=True
        )

    def restore(self, is_on: bool | None, brightness: int | None, color_temp_kelvin: int | None) -> None:
        self._is_on = is_on
        if brightness is not None:
            self._brightness = brightness
        if color_temp_kelvin is not None:
            self._color_temp_kelvin = color_temp_kelvin

    async def init_lights(self) -> None:
        async with self._lock:
            await self._init_locked()

    async def _init_locked(self) -> None:
        await self._connect_locked()
        if self._client is None:
            return
        try:
            for service in self._client.services:
                if service.uuid != SERVICE_UUID:
                    continue
                if any(char.uuid == READ_UUID for char in service.characteristics):
                    await self._client.start_notify(READ_UUID, self.on_start_notify)
                    await self._client.write_gatt_char(COMMAND_UUID, bytes.fromhex("73656c66"))
                    self._set_initialized(True)
                    self._log_recovered()
                    LOGGER.debug("[%s] Initialized", self._mac)
                    return
            self._log_failure("Cannot init: service %s or characteristic %s not found", SERVICE_UUID, READ_UUID)
        except (BleakError, TimeoutError) as error:
            self._log_failure("Cannot init: %r", error)

    async def _send(self, data: bytes) -> bool:
        async with self._lock:
            if self._is_initialized:
                await self._connect_locked()
            if not self._is_initialized or self._client is None:
                await self._init_locked()

            if self._client is None or not self._client.is_connected:
                LOGGER.warning("[%s] Command dropped: light not connected", self._mac)
                return False
            try:
                await self._client.write_gatt_char(WRITE_UUID, data)
            except (BleakError, TimeoutError) as error:
                LOGGER.warning("[%s] Cannot send command, reconnecting: %r", self._mac, error)
                self._set_initialized(False)
                self._start_reconnect()
                return False
            return True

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

    async def _connect_locked(self) -> None:
        if self._client is not None and self._client.is_connected:
            return
        LOGGER.debug("[%s] Trying to connect", self._mac)

        # Always look the device up again: the adapter or proxy that last saw it may have changed.
        self._get_device()
        if self._device is None:
            self._log_failure(
                "Cannot connect: device not seen by any Home Assistant Bluetooth adapter or proxy "
                "(out of range, or connected to another client such as the phone app)"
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
            LOGGER.debug("[%s] Connected via %s", self._mac, getattr(self._device, "details", None))
        except (BleakError, TimeoutError) as error:
            self._client = None
            self._set_initialized(False)
            self._log_failure("Cannot connect via %s: %r", getattr(self._device, "details", None), error)

    async def disconnect(self) -> None:
        self._should_reconnect = False
        if self._reconnect_task is not None:
            self._reconnect_task.cancel()
        async with self._lock:
            client, self._client = self._client, None
            if client is not None and client.is_connected:
                try:
                    await client.disconnect()
                except BleakError as error:
                    LOGGER.warning("[%s] Cannot disconnect: %r", self._mac, error)

    async def reconnect(self) -> None:
        while self._should_reconnect and not self._is_initialized:
            try:
                await self.init_lights()
            except Exception:
                LOGGER.exception("[%s] Unexpected error while reconnecting", self._mac)
            if not self._is_initialized:
                await asyncio.sleep(10)

    def on_disconnect(self, client: BleakClient) -> None:
        if self._should_reconnect:
            LOGGER.info("[%s] Connection lost, reconnecting", self._mac)
        LOGGER.debug("[%s] Disconnected", self._mac)
        self._client = None
        self._set_initialized(False)
        if self._should_reconnect:
            self._start_reconnect()

    def on_start_notify(self, sender: object, data: bytearray) -> None:
        LOGGER.debug("[%s] Notification from %s: %s", self._mac, sender, data.hex())

    def get_command(self, brightness: int, color_temp_kelvin: int) -> bytes:
        brightness = max(0, min(brightness, 254))
        color_temp_kelvin = max(self._kelvin_min, min(color_temp_kelvin, self._kelvin_max))
        warm_brightness = int(
            (1.0 - (float(color_temp_kelvin - self._kelvin_min) / float(self._kelvin_max - self._kelvin_min)))
            * 254.0
        )
        warm_white = int(((254 - warm_brightness) / 254.0) * brightness)
        cold_white = int((warm_brightness / 254.0) * brightness)
        return bytes.fromhex("0202") + warm_white.to_bytes(1, "big") + cold_white.to_bytes(1, "big")
