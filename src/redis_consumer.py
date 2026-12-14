import os
from dotenv import load_dotenv
load_dotenv()
import json
from collections import deque
import redis
import psycopg2
import os

REDIS_HOST = os.environ.get("REDIS_HOST", "localhost")
DB_HOST = os.environ.get("DB_HOST", "localhost")

r = redis.Redis(host=REDIS_HOST, port=6379, decode_responses=True)
pubsub = r.pubsub()
pubsub.subscribe('telemetry')

conn = psycopg2.connect(
    dbname="racing_telemetry", user="postgres", password=os.environ["POSTGRES_PASSWORD"], host=DB_HOST, port="5432"
)
cur = conn.cursor()



speed_window = deque(maxlen=5)



for message in pubsub.listen():
    if message['type'] != 'message':
        continue

    try:
        data = json.loads(message['data'])
    except Exception as e:
        print(f"Skipping bad message: {e}")
        continue
    # now insert `data` into the telemetry table
    cur.execute(
        "INSERT INTO telemetry (session_id, speed_kmh, rpm, gear, gas, brake, clutch, steer_angle, fuel, tyre_temp_fl, tyre_temp_fr, tyre_temp_rl, tyre_temp_rr, brake_temp_fl, brake_temp_fr, brake_temp_rl, brake_temp_rr) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
        (
            data['session_id'],
            data['speed_kmh'],
            data['rpm'],
            data['gear'],
            data['gas'],
            data['brake'],
            data['clutch'],
            data['steer_angle'],
            data['fuel'],
            data['tyre_temp_fl'],
            data['tyre_temp_fr'],
            data['tyre_temp_rl'],
            data['tyre_temp_rr'],
            data['brake_temp_fl'],
            data['brake_temp_fr'],
            data['brake_temp_rl'],
            data['brake_temp_rr']
        )
    )
    conn.commit()
   
    if len(speed_window) == speed_window.maxlen:
        speed_drop = speed_window[0] - data['speed_kmh']
    else:
        speed_drop = 0
    if data['brake'] > 0.5 and speed_drop > 20:
        print(f"Brake detected! Speed dropped by {speed_drop:.1f} km/h in the last 5 telemetry points.")
    speed_window.append(data['speed_kmh'])
    rolling_avg = sum(speed_window) / len(speed_window)
    print(f"Inserted telemetry for session {data['session_id']}, speed {data['speed_kmh']:.1f}, rolling_avg {rolling_avg:.1f}")


