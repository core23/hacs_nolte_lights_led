<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="custom_components/nolte_kitchen_lights_ble/brand/dark_icon.png">
  <img src="custom_components/nolte_kitchen_lights_ble/brand/icon.png" width="128" alt="Nolte Kitchen Lights BLE">
</picture>

# Nolte Kitchen Lights BLE

**Control your Nolte kitchen lighting straight from Home Assistant — over Bluetooth, without the vendor app and without a cloud account.**

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg?style=flat-square)](https://hacs.xyz)
[![Release](https://img.shields.io/github/v/release/core23/hacs_nolte_lights_led?display_name=tag&sort=semver&style=flat-square)](https://github.com/core23/hacs_nolte_lights_led/releases)
[![Validate](https://img.shields.io/github/actions/workflow/status/core23/hacs_nolte_lights_led/validate.yml?branch=main&label=validate&style=flat-square)](https://github.com/core23/hacs_nolte_lights_led/actions/workflows/validate.yml)
[![License](https://img.shields.io/github/license/core23/hacs_nolte_lights_led?style=flat-square)](LICENSE)

</div>

---

## About

Nolte kitchens can be fitted with the **LED-Emotion-Bluetooth-Modul**, which is normally
operated through the *Nolte Küchen Beleuchtung BT* smartphone app. This integration talks
to that module directly over Bluetooth Low Energy and exposes the lighting as a regular
Home Assistant light entity — so it can take part in automations, scenes and voice control.

Under the hood the Nolte lighting is not built by Nolte: it is the
[**L&S Emotion**](https://www.on-light.de/home/news/article/licht-das-zum-menschen-passt-intelligentes-beleuchtungsmanagement-mit-ls-emotion.html)
system by L&S Deutschland GmbH, a furniture-lighting supplier that also sells the same
tunable-white drivers to other kitchen and furniture manufacturers. Other L&S Emotion
installations therefore have a good chance of working with this integration even when they
are not branded Nolte — untested, so feedback is welcome.

> [!NOTE]
> This is an unofficial, community-maintained integration. It is not affiliated with,
> endorsed by, or supported by Nolte Küchen or L&S.

## Features

| Feature | Support |
| --- | --- |
| Turn on / off | ✅ |
| Brightness | ✅ |
| Color temperature | ✅ 2000 K – 6500 K |
| Setup via the Home Assistant UI | ✅ no YAML required |
| Automatic reconnect after a dropped BLE link | ✅ |
| State feedback from the device | ❌ the module does not report back, so the state is assumed |

## Requirements

- Home Assistant **2024.4.0** or newer
- A Bluetooth adapter set up in Home Assistant (the [`bluetooth`](https://www.home-assistant.io/integrations/bluetooth/) integration), within range of the light controller
- The Bluetooth MAC address of your controller — see [Finding the MAC address](#finding-the-mac-address)

## Installation

### HACS

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=core23&repository=hacs_nolte_lights_led&category=integration)

1. Open **HACS** in your Home Assistant instance
2. Open the three-dot menu in the top right corner and choose **Custom repositories**
3. Add `https://github.com/core23/hacs_nolte_lights_led` with category **Integration**
4. Search for *Nolte Kitchen Lights BLE* and download it
5. Restart Home Assistant

### Manual

Copy the folder `custom_components/nolte_kitchen_lights_ble` into the `custom_components`
folder of your Home Assistant configuration directory and restart Home Assistant.

## Setup

### Finding the MAC address

Scan for Bluetooth devices with an app such as **nRF Connect** and look for a device named
**`Quintic BLE`** — that is the light controller. Note down its MAC address, for example
`AA:BB:CC:DD:EE:FF`.

### Adding the integration

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=nolte_kitchen_lights_ble)

1. Go to **Settings → Devices & Services**
2. Click **Add Integration** and search for *Nolte Kitchen Lights BLE*
3. Enter the MAC address and, optionally, a name
4. Click **Submit**

### Changing the MAC address later

Open the integration under **Settings → Devices & Services**, click the **⋮** menu of the
entry and choose **Reconfigure**. Enter the new MAC address (and name, if you like). The
integration reloads; device, entity ID, history and automations are kept.

## Health check

Each controller gets a diagnostic **Connection** entity (`binary_sensor`, class
connectivity). It is `on` while the controller is connected and initialized and `off` while
Home Assistant cannot reach it, so you can alert on it with an automation.

## Troubleshooting

<details>
<summary><strong>Commands have no effect</strong></summary>

Make sure no other client — the *Nolte Küchen Beleuchtung BT* app, nRF Connect, or a
second Home Assistant instance — is holding a Bluetooth connection to the controller, and
check that it is within range of the adapter. Enabling debug logs shows whether the
connection is established at all.

</details>

<details>
<summary><strong>The light disappears from Home Assistant after my phone connected</strong></summary>

The controller accepts only **one** Bluetooth connection at a time. While your phone (or
the vendor app) is connected, the module stops advertising, so Home Assistant no longer
sees it and cannot connect. A forced takeover is not possible: an existing connection can
only be ended by the connected client or by the module itself.

To fix it:

1. Disconnect in the vendor app, or switch Bluetooth off on the phone. Swiping the app
   away is often not enough.
2. If the connection hangs, power-cycle the controller (mains off and on).
3. For permanent use with Home Assistant, avoid the vendor app so the module stays free.

</details>

<details>
<summary><strong>The light shows the wrong state</strong></summary>

The module never reports its state back, so Home Assistant works with an *assumed state*.
If the lights are switched at the physical wall switch or from the vendor app, Home
Assistant does not notice and will be out of sync until the next command.

</details>

<details>
<summary><strong>Enabling debug logs</strong></summary>

Add the following to your `configuration.yaml` and restart Home Assistant:

```yaml
logger:
  default: warning
  logs:
    custom_components.nolte_kitchen_lights_ble: debug
```

</details>

## Contributing

Issues and pull requests are welcome. Every push and pull request is validated with
[hassfest](https://developers.home-assistant.io/blog/2020/04/16/hassfest/) and the
[HACS action](https://github.com/hacs/action).

<details>
<summary><strong>Brand icons</strong></summary>

The icons live in [`custom_components/nolte_kitchen_lights_ble/brand`](custom_components/nolte_kitchen_lights_ble/brand)
and are picked up automatically by Home Assistant 2026.3 and newer. Older versions fall
back to the generic integration icon; to cover those as well, the same files can be
submitted to [home-assistant/brands](https://github.com/home-assistant/brands) under
`custom_integrations/nolte_kitchen_lights_ble/`.

They are generated, so edit the source and re-render instead of touching the PNGs:

```bash
python3 scripts/generate_brand_icon.py custom_components/nolte_kitchen_lights_ble/brand
```

</details>

<details>
<summary><strong>Cutting a release</strong></summary>

1. Bump `version` in [`custom_components/nolte_kitchen_lights_ble/manifest.json`](custom_components/nolte_kitchen_lights_ble/manifest.json)
2. Commit and push the change to `main`
3. Create a GitHub release with a tag matching that version, for example `v0.1.0`

HACS offers the newest release to users, so a release is required for the integration to
be installable.

</details>

## Credits

This project builds on [**arnekaiser/nolte_kitchen_lights_ble**](https://github.com/arnekaiser/nolte_kitchen_lights_ble)
by [@arnekaiser](https://github.com/arnekaiser), who reverse engineered the BLE protocol
and wrote the first working integration. This fork adds UI-based setup, device registry
support and HACS packaging.

## License

Released under the MIT License — see [LICENSE](LICENSE) for details.
