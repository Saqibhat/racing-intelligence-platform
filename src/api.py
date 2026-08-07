from fastapi import FastAPI
import psycopg2

app = FastAPI()
conn = psycopg2.connect(
    host="localhost",
    database="racing_telemetry",
    user="postgres",
    password="01932"
)
cur = conn.cursor()

@app.get("/current")
def get_current_telemetry():    
    try:
        cur.execute("SELECT * FROM telemetry ORDER BY recorded_at DESC LIMIT 1")
        row = cur.fetchone()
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
    