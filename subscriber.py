import paho.mqtt.client as mqtt
import psycopg2
import json
from datetime import datetime

conn = psycopg2.connect(host="localhost", database="smartgrid", user="postgres", password="postgres123")
cur = conn.cursor()

def on_connect(client, userdata, flags, rc, properties=None):
    print(f"Connected to EMQX broker with code {rc}")
    client.subscribe("energy/meters/#")
    print("Subscribed to energy/meters/#")

def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode())
        meter_id = msg.topic.split("/")[-1]
        cur.execute("""INSERT INTO energy_readings (meter_id, timestamp, power, voltage, current, frequency, energy) VALUES (%s, %s, %s, %s, %s, %s, %s)""", (meter_id, data.get("timestamp", datetime.now().isoformat()), data.get("power"), data.get("voltage"), data.get("current"), data.get("frequency"), data.get("energy")))
        conn.commit()
        print(f"Saved reading from meter {meter_id}")
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
client.connect("localhost", 1883, 60)
print("Starting subscriber...")
client.loop_forever()
