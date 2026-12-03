
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database import get_connection

app = FastAPI(
    title="Vehicle Analytics API",
    description="API for vehicle detection and analytics",
    version="1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def fetch_data(query):

    conn = get_connection()

    try:
        cursor = conn.cursor()
        cursor.execute(query)

        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]

        return [
            dict(zip(columns, row))
            for row in rows
        ]

    finally:
        cursor.close()
        conn.close()


@app.get("/")
def home():
    return {
        "message": "Vehicle Analytics API is running"
    }


@app.get("/api/summary")
def summary():

    data = fetch_data("""
        SELECT
            COUNT(*) AS total_vehicles,
            COUNT(*) FILTER (
                WHERE direction = 'Downward'
            ) AS downward_count,
            COUNT(*) FILTER (
                WHERE direction = 'Upward'
            ) AS upward_count
        FROM vehicle_events
    """)

    return data[0]


@app.get("/api/colors")
def colors():

    return fetch_data("""
        SELECT vehicle_color, COUNT(*) AS count
        FROM vehicle_events
        GROUP BY vehicle_color
        ORDER BY count DESC
    """)


@app.get("/api/types")
def vehicle_types():

    return fetch_data("""
        SELECT vehicle_type, COUNT(*) AS count
        FROM vehicle_events
        GROUP BY vehicle_type
        ORDER BY count DESC
    """)


@app.get("/api/recent")
def recent():

    return fetch_data("""
        SELECT
            event_id,
            vehicle_id,
            vehicle_type,
            vehicle_color,
            event_timestamp,
            direction
        FROM vehicle_events
        ORDER BY event_timestamp DESC
        LIMIT 10
    """)
