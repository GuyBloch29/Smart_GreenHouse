import os, json
from datetime import datetime, timedelta, timezone
from flask import Flask, jsonify, render_template, request
from pymongo import MongoClient
from dotenv import load_dotenv
from flask_cors import CORS
from paho.mqtt.client import Client as MQTTClient

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB = os.getenv("MONGO_DB", "greenhouse")
FLASK_PORT = int(os.getenv("FLASK_PORT", "5001"))
MQTT_HOST = os.getenv("MQTT_HOST", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))

TOPIC_DHT = "greenhouse/sensors/dht"
TOPIC_LIGHT = "greenhouse/sensors/light"
TOPIC_BUTTON = "greenhouse/actuators/emergency_button"
TOPIC_KNOB = "greenhouse/actuators/knob"

app = Flask(__name__)
CORS(app)

mongo = MongoClient(MONGO_URI)
db = mongo[MONGO_DB]

def iso_now(): return datetime.now(timezone.utc).isoformat()

def publish(topic, payload):
    c = MQTTClient()
    c.connect(MQTT_HOST, MQTT_PORT, 60)
    c.publish(topic, json.dumps(payload))
    c.disconnect()

@app.route("/")
def index(): return render_template("index.html")

@app.route("/manual")
def manual(): return render_template("manual.html")

@app.route("/api/latest")
def api_latest():
    since = datetime.now(timezone.utc) - timedelta(minutes=15)
    docs = list(db["readings"].find({"ts": {"$gte": since.isoformat()}}, {"_id": 0}).sort("ts", 1))
    return jsonify(docs)

@app.route("/api/alerts")
def api_alerts():
    since = datetime.now(timezone.utc) - timedelta(hours=1)
    docs = list(db["alerts"].find({"ts": {"$gte": since.isoformat()}}, {"_id": 0}).sort("ts", -1).limit(50))
    return jsonify(docs)

@app.route("/api/relays")
def api_relays():
    doc = db["relays"].find_one(sort=[("_id", -1)], projection={"_id": 0})
    if not doc: doc = {"fan": False, "pump": False, "ts": None}
    return jsonify(doc)

# Manual endpoints
@app.route("/api/manual/dht", methods=["POST"])
def manual_dht():
    data = request.get_json(force=True)
    t, h = data.get("temperature"), data.get("humidity")
    if t is None or h is None: return jsonify({"error": "temperature and humidity are required"}), 400
    publish(TOPIC_DHT, {"temperature": float(t), "humidity": float(h), "ts": iso_now()})
    return jsonify({"ok": True})

@app.route("/api/manual/light", methods=["POST"])
def manual_light():
    data = request.get_json(force=True); lux = data.get("lux")
    if lux is None: return jsonify({"error": "lux is required"}), 400
    publish(TOPIC_LIGHT, {"lux": int(lux), "ts": iso_now()})
    return jsonify({"ok": True})

@app.route("/api/manual/emergency", methods=["POST"])
def manual_emergency():
    publish(TOPIC_BUTTON, {"pressed": True, "ts": iso_now()})
    return jsonify({"ok": True})

@app.route("/api/manual/knob", methods=["POST"])
def manual_knob():
    data = request.get_json(force=True)
    target, value = data.get("target"), data.get("value")
    if target not in ("temperature", "humidity") or value is None:
        return jsonify({"error": "target must be temperature|humidity and value is required"}), 400
    publish(TOPIC_KNOB, {"target": target, "value": float(value), "ts": iso_now()})
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=FLASK_PORT, debug=True)
