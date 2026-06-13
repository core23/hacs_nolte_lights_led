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
First, you need to determine the MAC address of the light controller. This can be done using an app like **nRF Connect**. Look for a device named **"Quintic BLE"**.  

Once you have the MAC address, add the light controller to your `configuration.yaml`:  

```
light:
  - platform: nolte_kitchen_lights_ble
    name: "Kitchen light"
    mac: "XX:XX:XX:XX:XX:XX"
```
