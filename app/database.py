
import sqlite3
from pathlib import Path

# Store the database in the main project directory.
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "security.db"


def get_connection():
    """Create and return a SQLite database connection."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    """Create the tables required by the Drone Security Analyst."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Table 1: Video observations
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS video_frames (
                frame_id INTEGER PRIMARY KEY,
                timestamp TEXT NOT NULL,
                location TEXT NOT NULL,
                objects TEXT NOT NULL,
                description TEXT NOT NULL
            )
        """)

        # Table 2: Drone telemetry
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS telemetry (
                telemetry_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                location TEXT NOT NULL,
                altitude REAL
            )
        """)

        # Table 3: Security alerts
        cursor.executescript("""
            CREATE TABLE IF NOT EXISTS security_alerts (
                alert_id INTEGER PRIMARY KEY,
                timestamp TEXT NOT NULL,
                location TEXT NOT NULL,
                severity TEXT NOT NULL,
                message TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS video_observations (
                observation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_video TEXT NOT NULL,
                source_frame_id INTEGER NOT NULL,
                timestamp_seconds REAL NOT NULL,
                objects TEXT NOT NULL,
                people_count INTEGER,
                vehicles TEXT NOT NULL,
                animals TEXT NOT NULL,
                activities TEXT NOT NULL,
                scene_description TEXT NOT NULL,
                uncertainties TEXT NOT NULL,
                image_path TEXT NOT NULL,

                UNIQUE(source_video, source_frame_id)
            );

        """)
        
        
        cursor.execute("""CREATE TABLE IF NOT EXISTS video_alerts (
            alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_video TEXT NOT NULL,
            source_frame_id INTEGER NOT NULL,
            timestamp_seconds REAL NOT NULL,
            rule TEXT NOT NULL,
            severity TEXT NOT NULL,
            message TEXT NOT NULL,
            UNIQUE(source_video, source_frame_id, rule)
        );
        """)

        # Table 6: Drone flight telemetry
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS drone_telemetry (
                telemetry_id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_video TEXT NOT NULL,
                timestamp_seconds REAL NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                altitude REAL NOT NULL,
                heading REAL,
                camera_pitch REAL,
                camera_roll REAL,
                speed REAL,
                UNIQUE(source_video, timestamp_seconds)
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_drone_telemetry_timestamp
            ON drone_telemetry(source_video, timestamp_seconds)
        """)

        # Indexes help retrieve records faster.
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_frames_timestamp
            ON video_frames(timestamp)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_telemetry_timestamp
            ON telemetry(timestamp)
        """)

        connection.commit()
        print("Database initialized successfully!")

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
