"""The Nolte Kitchen Lights BLE integration."""

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_MAC, Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN, KELVIN_MAX, KELVIN_MIN
from .nolte_kitchen_lights import NolteKitchenLightsInstance

PLATFORMS = [Platform.BINARY_SENSOR, Platform.LIGHT]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    entry.runtime_data = NolteKitchenLightsInstance(
        entry.data[CONF_MAC], hass, KELVIN_MIN, KELVIN_MAX
    )
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        await entry.runtime_data.disconnect()
    return unloaded


async def async_migrate_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Version 2 keys device and entity on the entry id so the MAC can be changed."""
    if entry.version == 1:
        mac: str = entry.data[CONF_MAC]
        old_unique_id = f"nolte_kitchen_light_{mac.replace(':', '_').lower()}"

        @callback
        def _migrate(entity: er.RegistryEntry) -> dict[str, str] | None:
            if entity.unique_id == old_unique_id:
                return {"new_unique_id": entry.entry_id}
            return None

        await er.async_migrate_entries(hass, entry.entry_id, _migrate)

        registry = dr.async_get(hass)
        if (device := registry.async_get_device(identifiers={(DOMAIN, mac)})) is not None:
            registry.async_update_device(
                device.id, new_identifiers={(DOMAIN, entry.entry_id)}
            )
        hass.config_entries.async_update_entry(entry, version=2)
    return True
