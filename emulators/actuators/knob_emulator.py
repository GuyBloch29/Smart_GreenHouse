import json, os
from datetime import datetime, timezone
from paho.mqtt.client import Client as MQTTClient
from dotenv import load_dotenv

load_dotenv()
MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC = "greenhouse/actuators/knob"

def iso_now(): return datetime.now(timezone.utc).isoformat()

def main():
    c = MQTTClient(client_id="knob_emulator")
    c.connect(MQTT_HOST, MQTT_PORT, 60)
    print("Use: 't 32' (TEMP_MAX) or 'h 25' (HUM_MIN). Ctrl+C to exit.")
    try:
        while True:
            raw = input("> ").strip()
            if not raw: continue
            parts = raw.split()
            if len(parts) != 2: print("Format: t 32 | h 25"); continue
            k, v = parts[0].lower(), parts[1]
            try: val = float(v)
            except: print("Value must be a number."); continue
            if k == "t": payload = {"target": "temperature", "value": val, "ts": iso_now()}
            elif k == "h": payload = {"target": "humidity", "value": val, "ts": iso_now()}
            else: print("Unknown target. Use 't' or 'h'."); continue
            c.publish(TOPIC, json.dumps(payload))
            print("[KNOB] sent:", payload)
    except KeyboardInterrupt:
        pass
    finally:
        c.disconnect()

if __name__ == "__main__": main()
