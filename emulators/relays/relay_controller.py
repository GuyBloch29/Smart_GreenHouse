import json, os, time
from datetime import datetime, timezone
from paho.mqtt.client import Client as MQTTClient
from dotenv import load_dotenv

load_dotenv()
MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
TOPIC = "greenhouse/controls/commands"

STATE = {"fan": False, "pump": False, "ts": None}
def iso_now(): return datetime.now(timezone.utc).isoformat()

def on_message(client, userdata, msg):
    global STATE
    try: data = json.loads(msg.payload.decode("utf-8"))
    except Exception: print("[Relay] Non-JSON"); return
    STATE["fan"] = bool(data.get("fan", STATE["fan"]))
    STATE["pump"] = bool(data.get("pump", STATE["pump"]))
    STATE["ts"] = iso_now()
    print(f"[Relay] fan={STATE['fan']} pump={STATE['pump']} @ {STATE['ts']}")

def main():
    c = MQTTClient(client_id="relay_controller")
    c.on_message = on_message
    c.connect(MQTT_HOST, MQTT_PORT, 60)
    c.subscribe(TOPIC)
    print(f"[Relay] Listening {MQTT_HOST}:{MQTT_PORT} topic {TOPIC}")
    c.loop_start()
    try:
        while True: time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        c.loop_stop(); c.disconnect()

if __name__ == "__main__": main()
