# Blink(1) MQTT Documentation

## Installation

1. Add the repository to Home Assistant.
2. Install the Blink(1) MQTT add-on.
3. Configure MQTT settings.
4. Plug the Blink(1) into the Home Assistant host.
5. Start the add-on.
6. Check the logs.

The light should appear automatically via MQTT discovery.

## Troubleshooting

### Blink(1) not detected

Check the add-on logs. If you see:

```text
Blink(1) was not detected by blink1-tool.
