import json, os, random, time
from datetime import datetime, timezone
from paho.mqtt.client import Client as MQTTClient
from dotenv import load_dotenv

load_dotenv()
MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC = "greenhouse/sensors/light"

def iso_now(): return datetime.now(timezone.utc).isoformat()

def main():
    c = MQTTClient(client_id="light_emulator")
    c.connect(MQTT_HOST, MQTT_PORT, 60)
    print(f"[LIGHT] → {MQTT_HOST}:{MQTT_PORT} topic {TOPIC}")
    lux = 300
    try:
        while True:
            lux = max(0, lux + random.randint(-15, 15))
            payload = {"lux": int(lux), "ts": iso_now()}
            c.publish(TOPIC, json.dumps(payload))
            print("[LIGHT]", payload)
            time.sleep(2.5)
    except KeyboardInterrupt:
        pass
    finally:
        c.disconnect()

if __name__ == "__main__": main()
