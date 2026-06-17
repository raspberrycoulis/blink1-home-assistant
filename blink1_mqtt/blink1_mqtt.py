#!/usr/bin/env python3

import json
import os
import subprocess
import sys
import time
import paho.mqtt.client as mqtt


OPTIONS_PATH = "/data/options.json"
STATE_FILE = "/data/blink1_state.json"
BLINK1_TOOL = "/usr/local/bin/blink1-tool"


def load_options():
    with open(OPTIONS_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


OPTIONS = load_options()

MQTT_HOST = OPTIONS.get("mqtt_host", "core-mosquitto")
MQTT_PORT = int(OPTIONS.get("mqtt_port", 1883))
MQTT_USER = OPTIONS.get("mqtt_username", "")
MQTT_PASS = OPTIONS.get("mqtt_password", "")

DEVICE_NAME = OPTIONS.get("device_name", "Blink(1)")
UNIQUE_ID = OPTIONS.get("unique_id", "blink1_mqtt")

COMMAND_TOPIC = OPTIONS.get("command_topic", "blink1/set")
STATE_TOPIC = OPTIONS.get("state_topic", "blink1/state")
AVAILABILITY_TOPIC = OPTIONS.get("availability_topic", "blink1/availability")
DISCOVERY_PREFIX = OPTIONS.get("discovery_prefix", "homeassistant")

DISCOVERY_TOPIC = f"{DISCOVERY_PREFIX}/light/{UNIQUE_ID}/config"

RESTORE_STATE = bool(OPTIONS.get("restore_state", True))

LAST_R = int(OPTIONS.get("default_red", 255))
LAST_G = int(OPTIONS.get("default_green", 255))
LAST_B = int(OPTIONS.get("default_blue", 255))
LAST_BRIGHTNESS = int(OPTIONS.get("default_brightness", 255))
LAST_STATE = "OFF"


def log(message):
    print(message, flush=True)


def log_error(message):
    print(message, file=sys.stderr, flush=True)


def clamp(value, minimum=0, maximum=255):
    return max(minimum, min(maximum, int(value)))


def run_blink1_tool(args):
    command = [BLINK1_TOOL] + args

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False
        )

        if result.returncode != 0:
            log_error(f"blink1-tool error: {result.stderr.strip()}")
            return False

        return True

    except FileNotFoundError:
        log_error(f"blink1-tool not found at: {BLINK1_TOOL}")
        return False

    except Exception as error:
        log_error(f"Unexpected blink1-tool error: {error}")
        return False


def blink1_available():
    result = subprocess.run(
        [BLINK1_TOOL, "--list"],
        capture_output=True,
        text=True,
        check=False
    )

    output = f"{result.stdout}\n{result.stderr}"

    return result.returncode == 0 and "blink(1) list" in output and "serialnum" in output


def scale_colour(r, g, b, brightness):
    brightness = clamp(brightness)
    factor = brightness / 255

    return (
        int(clamp(r) * factor),
        int(clamp(g) * factor),
        int(clamp(b) * factor),
    )


def set_blink1_colour(r, g, b):
    r = clamp(r)
    g = clamp(g)
    b = clamp(b)

    colour_hex = f"{r:02x}{g:02x}{b:02x}"

    log(f"Setting Blink(1) colour to #{colour_hex.upper()}")

    return run_blink1_tool(["--rgb", colour_hex])


def turn_blink1_off():
    log("Turning Blink(1) off")
    return set_blink1_colour(0, 0, 0)


def load_last_state():
    global LAST_R, LAST_G, LAST_B, LAST_BRIGHTNESS, LAST_STATE

    if not RESTORE_STATE:
        return

    if not os.path.exists(STATE_FILE):
        return

    try:
        with open(STATE_FILE, "r", encoding="utf-8") as file:
            state = json.load(file)

        LAST_STATE = state.get("state", LAST_STATE)
        LAST_R = clamp(state.get("r", LAST_R))
        LAST_G = clamp(state.get("g", LAST_G))
        LAST_B = clamp(state.get("b", LAST_B))
        LAST_BRIGHTNESS = clamp(state.get("brightness", LAST_BRIGHTNESS))

        log(f"Restored state from {STATE_FILE}: {state}")

    except Exception as error:
        log_error(f"Could not restore state: {error}")


def save_last_state():
    if not RESTORE_STATE:
        return

    state = {
        "state": LAST_STATE,
        "r": LAST_R,
        "g": LAST_G,
        "b": LAST_B,
        "brightness": LAST_BRIGHTNESS
    }

    try:
        with open(STATE_FILE, "w", encoding="utf-8") as file:
            json.dump(state, file)

    except Exception as error:
        log_error(f"Could not save state: {error}")


def publish_discovery(client):
    payload = {
        "name": DEVICE_NAME,
        "unique_id": UNIQUE_ID,
        "schema": "json",
        "command_topic": COMMAND_TOPIC,
        "state_topic": STATE_TOPIC,
        "availability_topic": AVAILABILITY_TOPIC,
        "brightness": True,
        "supported_color_modes": ["rgb"],
        "device": {
            "identifiers": [UNIQUE_ID],
            "name": DEVICE_NAME,
            "manufacturer": "ThingM",
            "model": "Blink(1)"
        }
    }

    client.publish(
        DISCOVERY_TOPIC,
        json.dumps(payload),
        retain=True
    )

    log(f"Published MQTT discovery to {DISCOVERY_TOPIC}")


def publish_availability(client, available=True):
    client.publish(
        AVAILABILITY_TOPIC,
        "online" if available else "offline",
        retain=True
    )


def publish_state(client):
    if LAST_STATE == "OFF":
        payload = {
            "state": "OFF"
        }
    else:
        payload = {
            "state": "ON",
            "color_mode": "rgb",
            "color": {
                "r": LAST_R,
                "g": LAST_G,
                "b": LAST_B
            },
            "brightness": LAST_BRIGHTNESS
        }

    client.publish(
        STATE_TOPIC,
        json.dumps(payload),
        retain=True
    )

    log(f"Published state: {payload}")


def apply_current_state():
    if LAST_STATE == "OFF":
        return turn_blink1_off()

    scaled_r, scaled_g, scaled_b = scale_colour(
        LAST_R,
        LAST_G,
        LAST_B,
        LAST_BRIGHTNESS
    )

    return set_blink1_colour(scaled_r, scaled_g, scaled_b)


def on_connect(client, userdata, flags, reason_code, properties=None):
    if reason_code == 0:
        log(f"Connected to MQTT broker at {MQTT_HOST}:{MQTT_PORT}")
        client.subscribe(COMMAND_TOPIC)

        publish_discovery(client)
        publish_availability(client, True)
        publish_state(client)

        log(f"Subscribed to topic: {COMMAND_TOPIC}")
    else:
        log_error(f"Failed to connect to MQTT broker. Reason code: {reason_code}")


def on_disconnect(client, userdata, reason_code, properties=None):
    log(f"Disconnected from MQTT broker. Reason code: {reason_code}")


def on_message(client, userdata, msg):
    global LAST_R, LAST_G, LAST_B, LAST_BRIGHTNESS, LAST_STATE

    try:
        raw_payload = msg.payload.decode("utf-8")
        log(f"Received message on {msg.topic}: {raw_payload}")

        payload = json.loads(raw_payload)

        requested_state = payload.get("state", LAST_STATE).upper()

        if requested_state == "OFF":
            success = turn_blink1_off()

            if success:
                LAST_STATE = "OFF"
                save_last_state()
                publish_state(client)

            return

        if "color" in payload:
            colour = payload.get("color") or {}

            LAST_R = clamp(colour.get("r", LAST_R))
            LAST_G = clamp(colour.get("g", LAST_G))
            LAST_B = clamp(colour.get("b", LAST_B))

        if "brightness" in payload:
            LAST_BRIGHTNESS = clamp(payload.get("brightness", LAST_BRIGHTNESS))

        LAST_STATE = "ON"

        success = apply_current_state()

        if success:
            save_last_state()
            publish_state(client)

    except json.JSONDecodeError:
        log_error("Invalid JSON received from MQTT.")

    except Exception as error:
        log_error(f"Error handling MQTT message: {error}")


def create_mqtt_client():
    try:
        return mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    except AttributeError:
        return mqtt.Client()


def main():
    load_last_state()

    log("Starting Blink(1) MQTT add-on...")
    log(f"MQTT broker: {MQTT_HOST}:{MQTT_PORT}")
    log(f"Command topic: {COMMAND_TOPIC}")
    log(f"State topic: {STATE_TOPIC}")
    log(f"Discovery topic: {DISCOVERY_TOPIC}")

    if not blink1_available():
        log_error("Blink(1) was not detected by blink1-tool.")
        log_error("Check USB passthrough, udev access, and that the Blink(1) is physically connected.")
        # Do not exit immediately; Home Assistant add-ons can start before USB settles.
        time.sleep(5)

    client = create_mqtt_client()

    if MQTT_USER:
        client.username_pw_set(MQTT_USER, MQTT_PASS)

    client.will_set(
        AVAILABILITY_TOPIC,
        "offline",
        retain=True
    )

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect
    client.on_message = on_message

    client.connect(MQTT_HOST, MQTT_PORT, 60)

    try:
        client.loop_forever()
    except KeyboardInterrupt:
        log("Stopping Blink(1) MQTT add-on...")
        publish_availability(client, False)
        turn_blink1_off()
        client.disconnect()


if __name__ == "__main__":
    main()
