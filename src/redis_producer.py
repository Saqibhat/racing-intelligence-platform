import os
from dotenv import load_dotenv
load_dotenv()
import redis
import json
import psycopg2
import time
import random
import os

REDIS_HOST = os.environ.get("REDIS_HOST", "localhost")
DB_HOST = os.environ.get("DB_HOST", "localhost")

r = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)

conn =  psycopg2.connect(   
    dbname = "racing_telemetry", user = "postgres", password = os.environ["POSTGRES_PASSWORD"], host = DB_HOST, port = "5432"
)
cur = conn.cursor()

cur.execute(
    "INSERT INTO sessions (car_model, track, player_name, max_rpm, max_fuel, sector_count, created_at) VALUES (%s, %s, %s, %s, %s, %s, %s) RETURNING session_id",
    ("Ferrari 488 GT3", "Spa", "Saqib", 9000, 100, 3, time.strftime('%Y-%m-%d %H:%M:%S'))
)
session_id = cur.fetchone()[0]
conn.commit()

speed= 0
lap_start_time = time.time()
lap_duration_target = random.uniform(85, 95)  # ~90s Â± 5
lap_number = 1

for i in range (2500):

    speed += random.uniform(-35, 28)
    speed = max(0, min(speed, 260))
    rpm = random.randint(1000, 9000)
    gear = random.randint(1, 6)
    gas = random.uniform(0, 1)
    clutch = random.uniform(0, 1)
    steer_angle = random.uniform(-1, 1)
    brake = random.uniform(0, 1)
    tyre_temp_fl = random.uniform(60, 110)
    tyre_temp_fr = random.uniform(60, 110)
    tyre_temp_rl = random.uniform(60, 110)
    tyre_temp_rr = random.uniform(60, 110)
    brake_temp_fl = random.uniform(100, 700)
    brake_temp_fr = random.uniform(100, 700)
    brake_temp_rl = random.uniform(100, 700)
    brake_temp_rr = random.uniform(100, 700)

    elapsed = time.time() - lap_start_time
    if elapsed >= lap_duration_target:
        lap_time_ms = int(elapsed * 1000)

        cur.execute(
            "INSERT INTO laps (session_id, lap_number, lap_time_ms, is_valid_lap, position, is_in_pit) VALUES (%s, %s, %s, %s, %s, %s)",
            (session_id, lap_number, lap_time_ms, True, 1, False)
        )
        conn.commit()

        lap_number += 1
        lap_start_time = time.time()
        lap_duration_target = random.uniform(85, 95)

    telemetry_data= {
        "type": "telemetry",
        "session_id": session_id,
        "speed_kmh": speed,
        "rpm": rpm,
        "gear": gear,
        "gas": gas,
        "brake": brake,
        "clutch": clutch,
        "steer_angle": steer_angle,
        "fuel": 100,
        "tyre_temp_fl": tyre_temp_fl,
        "tyre_temp_fr": tyre_temp_fr,
        "tyre_temp_rl": tyre_temp_rl,
        "tyre_temp_rr": tyre_temp_rr,
        "brake_temp_fl": brake_temp_fl,
        "brake_temp_fr": brake_temp_fr,
        "brake_temp_rl": brake_temp_rl,
        "brake_temp_rr": brake_temp_rr
            
        }

    r.publish('telemetry',json.dumps(telemetry_data))
    time.sleep(0.1)
cur.close()
conn.close()
