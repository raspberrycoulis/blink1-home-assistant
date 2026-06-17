Blink(1) Home Assistant Add-on

A Home Assistant add-on for controlling a ThingM Blink(1) USB RGB notification light over MQTT.

This add-on exposes the Blink(1) as an MQTT-discovered RGB light in Home Assistant, allowing it to be controlled from dashboards, automations, scripts and scenes.

Features

* MQTT discovery
* On/off control
* RGB colour control
* Brightness control
* Preserves colour when brightness changes
* Optional state restore
* Configurable MQTT broker settings
* Uses blink1-tool internally
* Designed for ThingM Blink(1) USB devices

Requirements

* Home Assistant OS or Supervised install with add-on support
* MQTT broker, such as the official Mosquitto add-on
* ThingM Blink(1) USB device plugged into the Home Assistant host

Installation

1. In Home Assistant, go to Settings → Add-ons → Add-on Store.
2. Open the three-dot menu in the top-right.
3. Select Repositories.
4. Add this repository:

https://github.com/raspberrycoulis/blink1-home-assistant

5. Install Blink(1) MQTT.
6. Configure the MQTT settings.
7. Start the add-on.
8. Check the add-on logs.

The light should appear automatically in Home Assistant via MQTT discovery.

MQTT configuration

If you are using the official Mosquitto add-on, the default host is usually:

core-mosquitto

Default port:

1883

Set the MQTT username and password if your broker requires authentication.

Add-on options

Option	Description
mqtt_host	MQTT broker hostname or IP address
mqtt_port	MQTT broker port
mqtt_username	MQTT username, if required
mqtt_password	MQTT password, if required
device_name	Display name used in Home Assistant
unique_id	Unique ID for the MQTT light entity
command_topic	MQTT topic used for commands
state_topic	MQTT topic used for state updates
availability_topic	MQTT topic used for availability
discovery_prefix	MQTT discovery prefix, usually homeassistant
default_red	Default red value, 0–255
default_green	Default green value, 0–255
default_blue	Default blue value, 0–255
default_brightness	Default brightness value, 0–255
restore_state	Restore the last known state after restart

Default topics

blink1/set
blink1/state
blink1/availability

Manual YAML not required

This add-on publishes MQTT discovery automatically.

You do not need to manually add an MQTT light to configuration.yaml.

If you previously added one manually, remove it to avoid duplicate entities.

Troubleshooting

The add-on starts but no light appears

Check that MQTT discovery is enabled in Home Assistant and that the add-on can connect to your MQTT broker.

Also check the add-on logs for connection errors.

Blink(1) is not detected

Make sure the Blink(1) is plugged into the Home Assistant host, not another Raspberry Pi or separate machine.

The add-on needs direct USB access to the device.

The light appears but does not respond

Check:

* MQTT broker host
* MQTT username and password
* command topic
* add-on logs
* whether the Blink(1) is visible to the host

Duplicate light entities appear

Remove any manually configured MQTT light from configuration.yaml.

This add-on creates its own MQTT-discovered light entity.

Credits

Built around the ThingM Blink(1) and blink1-tool.

This is a small add-on for making a tiny USB light behave like a useful Home Assistant notification device, rather than just sitting there looking smug.
