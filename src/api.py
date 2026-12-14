import os
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI
import psycopg2
import os

DB_HOST = os.environ.get("DB_HOST", "localhost")

app = FastAPI()
conn = psycopg2.connect(
    host=DB_HOST,
     database="racing_telemetry",
    user="postgres",
    password=os.environ["POSTGRES_PASSWORD"]
)
cur = conn.cursor()

@app.get("/current")
def get_current_telemetry():    
    try:
        cur.execute("SELECT * FROM telemetry ORDER BY recorded_at DESC LIMIT 1")
        row = cur.fetchone()
        if row is None:
            return {"message": "No telemetry data available yet"}
        column_names = [desc[0] for desc in cur.description]
        result = dict(zip(column_names, row))
        return result
    except Exception as e:
        return {"error": str(e)}

@app.get("/history")
def get_historical_telemetry(limit: int = 50):
    try:
        cur.execute("SELECT * FROM telemetry ORDER BY recorded_at DESC LIMIT %s", (limit,))
        rows = cur.fetchall()
    
        column_names = [desc[0] for desc in cur.description]
        result = [dict(zip(column_names, row)) for row in rows]
        return result
    except Exception as e:  
        return {"error": str(e)}

@app.get("/stats")
def get_stats(session_id: int = None):
    try:
        if session_id is not None:
            cur.execute("SELECT AVG(speed_kmh) AS avg_speed, MAX(rpm) AS max_rpm, COUNT(*) AS total_ticks FROM telemetry WHERE session_id = %s", (session_id,))
        else:
            cur.execute("SELECT AVG(speed_kmh) AS avg_speed, MAX(rpm) AS max_rpm, COUNT(*) AS total_ticks FROM telemetry")
        row = cur.fetchone()
        column_names = [desc[0] for desc in cur.description]
        result = dict(zip(column_names, row))
        return result
    except Exception as e:
        return {"error": str(e)}

@app.get("/best_lap")
def get_best_lap(session_id: int):
    try:
        cur.execute("SELECT MIN(lap_time_ms) AS best_lap_ms FROM laps WHERE session_id = %s", (session_id,))
        row = cur.fetchone()
        if row is None:
            return {"message": "No laps recorded for this session yet"}
        column_names = [desc[0] for desc in cur.description]
        result = dict(zip(column_names, row))
        return result
    except Exception as e:
        return {"error": str(e)}

@app.get("/consistency")
def get_consistency(session_id: int):
    try:
        cur.execute("SELECT STDDEV(lap_time_ms) AS consistency_score FROM laps WHERE session_id = %s", (session_id,))
        row = cur.fetchone()
        if row is None:
            return {"message": "No laps recorded for this session yet"}
        column_names = [desc[0] for desc in cur.description]
        result = dict(zip(column_names, row))
        return result
    except Exception as e:
        return {"error": str(e)}
