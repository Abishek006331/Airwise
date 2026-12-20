
import sqlite3
import os

DB_PATH = os.path.join(
    os.path.dirname(__file__),
    "airwise.db"
)


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_table():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS air_quality (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            latitude REAL,
            longitude REAL,
            recorded_at TEXT,
            pm10 REAL,
            pm2_5 REAL,
            carbon_monoxide REAL,
            nitrogen_dioxide REAL,
            ozone REAL,
            us_aqi REAL
        )
    """)

    conn.commit()
    conn.close()


def save_air_quality(latitude, longitude, data):

    current = data.get("current", {})

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO air_quality (
            latitude,
            longitude,
            recorded_at,
            pm10,
            pm2_5,
            carbon_monoxide,
            nitrogen_dioxide,
            ozone,
            us_aqi
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        latitude,
        longitude,
        current.get("time"),
        current.get("pm10"),
        current.get("pm2_5"),
        current.get("carbon_monoxide"),
        current.get("nitrogen_dioxide"),
        current.get("ozone"),
        current.get("us_aqi")
    ))

    conn.commit()
    record_id = cursor.lastrowid
    conn.close()

    return record_id


def get_air_quality_history(latitude, longitude, limit=20):

    conn = get_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM air_quality
        WHERE latitude = ? AND longitude = ?
        ORDER BY id DESC
        LIMIT ?
    """, (latitude, longitude, limit))

    records = [dict(row) for row in cursor.fetchall()]

    conn.close()

    return records


create_table()
