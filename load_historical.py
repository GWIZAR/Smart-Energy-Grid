import psycopg2
import random
from datetime import datetime, timedelta

conn = psycopg2.connect(host="localhost", database="smartgrid", user="postgres", password="postgres123")
cur = conn.cursor()

def get_power_factor(hour):
    if 7 <= hour <= 9:
        return random.uniform(3.0, 5.0)
    elif 18 <= hour <= 21:
        return random.uniform(4.0, 6.0)
    elif 0 <= hour <= 5:
        return random.uniform(0.5, 1.5)
    else:
        return random.uniform(1.5, 3.0)

meter_ids = [str(random.randint(1000000000, 9999999999)) for _ in range(1000)]

start_date = datetime.now() - timedelta(weeks=4)
end_date = datetime.now()
current_time = start_date

batch = []
batch_size = 10000
total = 0

print("Loading 4 weeks of historical data...")

while current_time < end_date:
    for meter_id in meter_ids:
        factor = get_power_factor(current_time.hour)
        voltage = round(random.uniform(219, 241), 2)
        current = round(random.uniform(5, 15) * factor, 2)
        power = round(voltage * current * random.uniform(0.85, 0.99), 2)
        frequency = round(random.uniform(49.9, 50.1), 2)
        energy = round(power * (5/60), 4)
        batch.append((meter_id, current_time, power, voltage, current, frequency, energy))

    if len(batch) >= batch_size:
        cur.executemany("""
            INSERT INTO energy_readings (meter_id, timestamp, power, voltage, current, frequency, energy)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, batch)
        conn.commit()
        total += len(batch)
        print(f"Inserted {total} rows so far...")
        batch = []

    current_time += timedelta(minutes=5)

if batch:
    cur.executemany("""
        INSERT INTO energy_readings (meter_id, timestamp, power, voltage, current, frequency, energy)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, batch)
    conn.commit()
    total += len(batch)

print(f"Done! Total rows inserted: {total}")
cur.close()
conn.close()
