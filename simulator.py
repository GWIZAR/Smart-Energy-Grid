import paho.mqtt.client as mqtt
import json
import time
import random
from datetime import datetime

meter_ids = [str(random.randint(1000000000, 9999999999)) for _ in range(1000)]

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.connect("localhost", 1883, 60)
client.loop_start()

def get_power_factor(hour):
    if 7 <= hour <= 9:
        return random.uniform(3.0, 5.0)
    elif 18 <= hour <= 21:
        return random.uniform(4.0, 6.0)
    elif 0 <= hour <= 5:
        return random.uniform(0.5, 1.5)
    else:
        return random.uniform(1.5, 3.0)

print(f"Starting simulation for {len(meter_ids)} meters...")

while True:
    hour = datetime.now().hour
    for meter_id in meter_ids:
        factor = get_power_factor(hour)
        voltage = round(random.uniform(219, 241), 2)
        current = round(random.uniform(5, 15) * factor, 2)
        power = round(voltage * current * random.uniform(0.85, 0.99), 2)
        frequency = round(random.uniform(49.9, 50.1), 2)
        energy = round(power * (5/60), 4)
        payload = json.dumps({
            "timestamp": datetime.now().isoformat(),
            "power": power,
            "voltage": voltage,
            "current": current,
            "frequency": frequency,
            "energy": energy
        })
        client.publish(f"energy/meters/{meter_id}", payload)
    print(f"Published data for {len(meter_ids)} meters at {datetime.now().strftime('%H:%M:%S')}")
    time.sleep(300)
