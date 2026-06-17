# Blink(1) MQTT

Home Assistant add-on for controlling a ThingM Blink(1) USB RGB notification light as an MQTT-discovered RGB light.

## Features

- MQTT discovery
- On/off control
- RGB colour control
- Brightness control
- Persistent state restore
- Configurable MQTT broker settings
- Uses `blink1-tool` internally

## Typical MQTT settings

For the official Mosquitto add-on:

- `mqtt_host`: `core-mosquitto`
- `mqtt_port`: `1883`

Set username and password if your broker requires them.

## Notes

This add-on requires the Blink(1) device to be plugged into the Home Assistant host, not another Raspberry Pi on the network.
