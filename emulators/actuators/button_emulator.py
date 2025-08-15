import json, os
from datetime import datetime, timezone
from paho.mqtt.client import Client as MQTTClient
from dotenv import load_dotenv

load_dotenv()
MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC = "greenhouse/actuators/emergency_button"

def iso_now(): return datetime.now(timezone.utc).isoformat()

def main():
    c = MQTTClient(client_id="button_emulator")
    c.connect(MQTT_HOST, MQTT_PORT, 60)
    print("[BUTTON] Press Enter to send EMERGENCY; Ctrl+C to exit.")
    try:
        while True:
            input()
            c.publish(TOPIC, json.dumps({"pressed": True, "ts": iso_now()}))
            print("[BUTTON] EMERGENCY sent")
    except KeyboardInterrupt:
        pass
    finally:
        c.disconnect()

if __name__ == "__main__": main()
