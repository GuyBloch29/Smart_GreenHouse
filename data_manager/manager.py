import json
import os
import time
from datetime import datetime, timezone

from paho.mqtt.client import Client as MQTTClient
from pymongo import MongoClient
from dotenv import load_dotenv

load_dotenv()

MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "greenhouse")
TEMP_MAX = float(os.getenv("TEMP_MAX", "35"))
HUM_MIN = float(os.getenv("HUM_MIN", "20"))

TOPIC_DHT = "greenhouse/sensors/dht"
TOPIC_LIGHT = "greenhouse/sensors/light"
TOPIC_BUTTON = "greenhouse/actuators/emergency_button"
TOPIC_KNOB = "greenhouse/actuators/knob"
TOPIC_ALERTS = "greenhouse/alerts"
TOPIC_COMMANDS = "greenhouse/controls/commands"

def iso_now(): return datetime.now(timezone.utc).isoformat()

def safe_json(msg):
    try: return json.loads(msg)
    except Exception: return None

class DataManager:
    def __init__(self):
        self.mongo = MongoClient(MONGO_URI)
        self.db = self.mongo[MONGO_DB]
        self.readings = self.db["readings"]
        self.alerts = self.db["alerts"]
        self.relay_states = self.db["relays"]
        self.thresholds = {"TEMP_MAX": TEMP_MAX, "HUM_MIN": HUM_MIN}

        self.mqtt = MQTTClient(client_id="data_manager")
        self.mqtt.on_connect = self.on_connect
        self.mqtt.on_message = self.on_message
        self.mqtt.connect(MQTT_HOST, MQTT_PORT, keepalive=60)

        print(f"[DataManager] MQTT {MQTT_HOST}:{MQTT_PORT} | Mongo {MONGO_URI} DB={MONGO_DB}")
        print(f"[DataManager] Thresholds: {self.thresholds}")

    def on_connect(self, client, userdata, flags, reason_code, properties=None):
        print("[DataManager] MQTT connected")
        client.subscribe(TOPIC_DHT)
        client.subscribe(TOPIC_LIGHT)
        client.subscribe(TOPIC_BUTTON)
        client.subscribe(TOPIC_KNOB)

    def publish_alert(self, level, message):
         payload = {"level": level, "message": message, "ts": iso_now()}
         self.alerts.insert_one(payload.copy())  # חשוב: עותק, כדי שלא ייכנס _id ל-payload המקורי
         self.mqtt.publish(TOPIC_ALERTS, json.dumps(payload), qos=1)
         print(f"[ALERT] {level.upper()}: {message}")

    def publish_commands(self, fan=None, pump=None):
        state = self.relay_states.find_one(sort=[("_id", -1)]) or {"fan": False, "pump": False}
        if fan is not None: state["fan"] = bool(fan)
        if pump is not None: state["pump"] = bool(pump)
        state["ts"] = iso_now()
        self.relay_states.insert_one(state)
        self.mqtt.publish(TOPIC_COMMANDS, json.dumps({"fan": state["fan"], "pump": state["pump"]}), qos=1)
        print(f"[COMMANDS] fan={state['fan']} pump={state['pump']}")

    def process_reading(self, doc):
        if doc.get("sensor") == "dht":
            t, h = doc.get("temperature"), doc.get("humidity")
            if t is not None and t > self.thresholds["TEMP_MAX"]:
                self.publish_alert("warning", f"High temperature: {t}°C > {self.thresholds['TEMP_MAX']} → fan ON")
                self.publish_commands(fan=True)
            if h is not None and h < self.thresholds["HUM_MIN"]:
                self.publish_alert("warning", f"Low humidity: {h}% < {self.thresholds['HUM_MIN']} → pump ON")
                self.publish_commands(pump=True)

    def on_message(self, client, userdata, msg):
        payload = safe_json(msg.payload.decode("utf-8", errors="ignore"))
        if not payload:
            print(f"[WARN] Non-JSON on {msg.topic}"); return
        payload["ts"] = payload.get("ts") or iso_now()

        if msg.topic in (TOPIC_DHT, TOPIC_LIGHT):
            sensor_type = "dht" if msg.topic == TOPIC_DHT else "light"
            payload["sensor"] = sensor_type
            self.readings.insert_one(payload)
            print(f"[Data] {sensor_type}: {payload}")
            self.process_reading(payload)

        elif msg.topic == TOPIC_BUTTON:
            if payload.get("pressed"):
                self.publish_alert("alarm", "Emergency button pressed → relays OFF")
                self.publish_commands(fan=False, pump=False)

        elif msg.topic == TOPIC_KNOB:
            target, value = payload.get("target"), payload.get("value")
            if target == "temperature" and isinstance(value, (int, float)):
                self.thresholds["TEMP_MAX"] = float(value)
                self.publish_alert("info", f"Temperature threshold updated to {value}°C")
            elif target == "humidity" and isinstance(value, (int, float)):
                self.thresholds["HUM_MIN"] = float(value)
                self.publish_alert("info", f"Humidity threshold updated to {value}%")
            else:
                self.publish_alert("info", f"Knob received: {payload}")

    def run(self):
        self.mqtt.loop_start()
        try:
            while True: time.sleep(0.5)
        except KeyboardInterrupt: pass
        finally:
            self.mqtt.loop_stop(); self.mqtt.disconnect(); self.mongo.close()

if __name__ == "__main__":
    DataManager().run()
