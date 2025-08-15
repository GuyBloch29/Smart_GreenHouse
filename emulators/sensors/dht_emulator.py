import json, os, random, time
from datetime import datetime, timezone
from paho.mqtt.client import Client as MQTTClient
from dotenv import load_dotenv

load_dotenv()
MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC = "greenhouse/sensors/dht"

def iso_now(): return datetime.now(timezone.utc).isoformat()

def main():
    c = MQTTClient(client_id="dht_emulator")
    c.connect(MQTT_HOST, MQTT_PORT, 60)
    print(f"[DHT] → {MQTT_HOST}:{MQTT_PORT} topic {TOPIC}")
    t, h = 28.0, 45.0
    try:
        while True:
            t += random.uniform(-0.3, 0.5)
            h += random.uniform(-1.0, 1.0)
            payload = {"temperature": round(t,2), "humidity": round(h,2), "ts": iso_now()}
            c.publish(TOPIC, json.dumps(payload))
            print("[DHT]", payload)
            time.sleep(2)
    except KeyboardInterrupt:
        pass
    finally:
        c.disconnect()

if __name__ == "__main__": main()
