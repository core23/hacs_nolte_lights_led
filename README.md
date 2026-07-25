# Nolte Kitchen Lights BLE

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://hacs.xyz)
[![Release](https://img.shields.io/github/v/release/core23/nolte_kitchen_lights_ble?display_name=tag&sort=semver)](https://github.com/core23/nolte_kitchen_lights_ble/releases)
[![Validate](https://github.com/core23/nolte_kitchen_lights_ble/actions/workflows/validate.yml/badge.svg)](https://github.com/core23/nolte_kitchen_lights_ble/actions/workflows/validate.yml)
[![License](https://img.shields.io/github/license/core23/nolte_kitchen_lights_ble)](LICENSE)

Unofficial Home Assistant integration for Nolte kitchen lights with LED-Emotion-Bluetooth-Modul.

## Features

- Turn the kitchen lights on and off
- Brightness control
- Color temperature control (2000 K – 6500 K)
- Setup through the Home Assistant UI (config flow), no YAML required

## Requirements

- Home Assistant 2024.4.0 or newer
- A working Bluetooth adapter set up in Home Assistant (the `bluetooth` integration),
  within range of the light controller

## Installation

### HACS (recommended)

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=core23&repository=nolte_kitchen_lights_ble&category=integration)

1. Open HACS in your Home Assistant instance
2. Click the three-dot menu in the top right corner and select **Custom repositories**
3. Add `https://github.com/core23/nolte_kitchen_lights_ble` with category **Integration**
4. Search for "Nolte Kitchen Lights BLE" and install it
5. Restart Home Assistant

### Manual

Copy the folder `custom_components/nolte_kitchen_lights_ble` into the `custom_components`
folder of your Home Assistant configuration directory and restart Home Assistant.

## Usage

First, determine the Bluetooth MAC address of your light controller using an app like **nRF Connect**. Look for a device named **"Quintic BLE"**.

Then add the integration via the Home Assistant UI:

1. Go to **Settings → Devices & Services**
2. Click **Add Integration** and search for "Nolte Kitchen Lights BLE"
3. Enter the MAC address and an optional name
4. Click **Submit**

## Troubleshooting

The device does not report its state, so the integration works with an assumed state.
If commands are not applied, verify that the controller is in range and that no other
app (for example nRF Connect or the vendor app) holds an active Bluetooth connection.

To collect debug logs, add the following to your `configuration.yaml` and restart:

```yaml
logger:
  default: warning
  logs:
    custom_components.nolte_kitchen_lights_ble: debug
```

## Contributing

Issues and pull requests are welcome. Every push and pull request is validated with
[hassfest](https://developers.home-assistant.io/blog/2020/04/16/hassfest/) and the
[HACS action](https://github.com/hacs/action).

### Brand icon

The icon lives in [`custom_components/nolte_kitchen_lights_ble/brand`](custom_components/nolte_kitchen_lights_ble/brand)
and is picked up automatically by Home Assistant 2026.3 and newer. Older versions fall
back to the generic integration icon; to cover those as well, the same files can be
submitted to [home-assistant/brands](https://github.com/home-assistant/brands) under
`custom_integrations/nolte_kitchen_lights_ble/`.

The icons are generated, so edit the source and re-render them instead of touching the PNGs:

```bash
python3 scripts/generate_brand_icon.py custom_components/nolte_kitchen_lights_ble/brand
```

### Releasing

1. Bump `version` in [`custom_components/nolte_kitchen_lights_ble/manifest.json`](custom_components/nolte_kitchen_lights_ble/manifest.json)
2. Commit and push the change to `main`
3. Create a GitHub release with a tag matching that version (for example `v0.1.0`)

HACS offers the newest release to users, so a release is required for the integration
to be installable.

## License

This project is licensed under the MIT License – see the [LICENSE](LICENSE) file for details.
