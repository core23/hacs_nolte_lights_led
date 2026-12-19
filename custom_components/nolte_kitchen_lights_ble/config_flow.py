"""Config flow for Nolte Kitchen Lights BLE."""

from __future__ import annotations

import re

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.config_entries import ConfigFlowResult
from homeassistant.const import CONF_MAC, CONF_NAME
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import CONNECTION_BLUETOOTH
from homeassistant.helpers.selector import (
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .const import DOMAIN

MAC_REGEX = re.compile(r"^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$")

_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_MAC): TextSelector(TextSelectorConfig(type=TextSelectorType.TEXT)),
        vol.Optional(CONF_NAME): TextSelector(TextSelectorConfig(type=TextSelectorType.TEXT)),
    }
)


class NolteKitchenLightsConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 2

    async def async_step_user(self, user_input: dict | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            mac = user_input[CONF_MAC].upper()
            if not MAC_REGEX.match(mac):
                errors[CONF_MAC] = "invalid_mac"
            else:
                await self.async_set_unique_id(mac)
                self._abort_if_unique_id_configured()

                name = user_input.get(CONF_NAME) or mac
                return self.async_create_entry(
                    title=name,
                    data={CONF_MAC: mac, CONF_NAME: name},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=_SCHEMA,
            errors=errors,
        )

    async def async_step_reconfigure(self, user_input: dict | None = None) -> ConfigFlowResult:
        entry = self._get_reconfigure_entry()
        errors: dict[str, str] = {}

        if user_input is not None:
            mac = user_input[CONF_MAC].upper()
            if not MAC_REGEX.match(mac):
                errors[CONF_MAC] = "invalid_mac"
            elif any(
                other.entry_id != entry.entry_id and other.unique_id == mac
                for other in self._async_current_entries(include_ignore=False)
            ):
                errors[CONF_MAC] = "already_configured"
            else:
                name = user_input.get(CONF_NAME) or mac
                device = dr.async_get(self.hass).async_get_device(
                    identifiers={(DOMAIN, entry.entry_id)}
                )
                if device is not None:
                    dr.async_get(self.hass).async_update_device(
                        device.id, new_connections={(CONNECTION_BLUETOOTH, mac)}
                    )
                return self.async_update_reload_and_abort(
                    entry,
                    unique_id=mac,
                    title=name,
                    data_updates={CONF_MAC: mac, CONF_NAME: name},
                )

        return self.async_show_form(
            step_id="reconfigure",
            data_schema=self.add_suggested_values_to_schema(
                _SCHEMA, {CONF_MAC: entry.data[CONF_MAC], CONF_NAME: entry.data[CONF_NAME]}
            ),
            errors=errors,
        )
