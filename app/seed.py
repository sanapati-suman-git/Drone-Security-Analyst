
import json
from app.database import get_connection


FRAMES = [
    (1, "2026-12-01 00:01", "Main Gate",
     ["Person"], "A person standing near the main gate."),

    (2, "2026-12-01 00:05", "Main Gate",
     ["Person"], "A person still standing near the main gate."),

    (3, "2026-12-01 12:00", "Garage",
     ["Blue Ford F150"], "A blue Ford F150 spotted near the garage."),

    (4, "2026-12-01 14:30", "Main Gate",
     ["Blue Ford F150"], "A blue Ford F150 entering through the main gate."),

    (5, "2026-12-01 18:00", "Parking Area",
     ["Person"], "A person walking through the parking area.")
]


TELEMETRY = [
    ("2026-12-01 00:01", "Main Gate", 12),
    ("2026-12-01 12:00", "Garage", 15),
    ("2026-12-01 14:30", "Main Gate", 14)
]


ALERTS = [
    (1, "2026-12-01 00:01", "Main Gate",
     "High", "Person detected near the main gate at midnight.")
]


def seed_database():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Insert video observations
        cursor.executemany("""
            INSERT OR REPLACE INTO video_frames
            (frame_id, timestamp, location, objects, description)
            VALUES (?, ?, ?, ?, ?)
        """, [
            (frame_id, timestamp, location,
             json.dumps(objects), description)
            for frame_id, timestamp, location, objects, description in FRAMES
        ])

        # Insert telemetry
        cursor.executemany("""
            INSERT INTO telemetry
            (timestamp, location, altitude)
            SELECT ?, ?, ?
            WHERE NOT EXISTS (
                SELECT 1 FROM telemetry
                WHERE timestamp = ? AND location = ?
            )
        """, [
            (timestamp, location, altitude, timestamp, location)
            for timestamp, location, altitude in TELEMETRY
        ])

        # Insert security alerts
        cursor.executemany("""
            INSERT OR REPLACE INTO security_alerts
            (alert_id, timestamp, location, severity, message)
            VALUES (?, ?, ?, ?, ?)
        """, ALERTS)

        connection.commit()
        print("Sample data inserted successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    seed_database()
