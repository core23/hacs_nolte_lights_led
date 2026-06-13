# Nolte Kitchen Lights BLE
Unoffical Home Assistant integration for Nolte kitchen lights with LED-Emotion-Bluetooth-Modul

## Installation

### HACS (recommended)

1. Open HACS in your Home Assistant instance
2. Click the three-dot menu in the top right corner and select **Custom repositories**
3. Add `https://github.com/core23/nolte_kitchen_lights_ble` with category **Integration**
4. Search for "Nolte Kitchen Lights BLE" and install it
5. Restart Home Assistant

### Manual

Copy the folder `nolte_kitchen_lights_ble` into the `custom_components` folder of your Home Assistant instance and restart Home Assistant.

## Usage

First, determine the Bluetooth MAC address of your light controller using an app like **nRF Connect**. Look for a device named **"Quintic BLE"**.

Then add the integration via the Home Assistant UI:

1. Go to **Settings → Devices & Services**
2. Click **Add Integration** and search for "Nolte Kitchen Lights BLE"
3. Enter the MAC address and an optional name
4. Click **Submit**
