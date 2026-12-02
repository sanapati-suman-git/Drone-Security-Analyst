
from app.database import get_connection

SOURCE_VIDEO = "drone_sample.mp4"

# Synthetic placeholder flight path.
# Replace these coordinates with real property/drone coordinates later.
BASE_LATITUDE = 17.0000
BASE_LONGITUDE = 78.0000

def seed_drone_telemetry():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        for timestamp in range(0, 25, 2):
            # Small simulated movement for demonstration.
            latitude = BASE_LATITUDE + (timestamp * 0.00001)
            longitude = BASE_LONGITUDE + (timestamp * 0.00001)

            altitude = 30 + (timestamp * 0.2)
            heading = 90
            camera_pitch = -45
            camera_roll = 0
            speed = 5.0

            cursor.execute("""
                INSERT OR REPLACE INTO drone_telemetry (
                    source_video,
                    timestamp_seconds,
                    latitude,
                    longitude,
                    altitude,
                    heading,
                    camera_pitch,
                    camera_roll,
                    speed
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                SOURCE_VIDEO,
                timestamp,
                latitude,
                longitude,
                altitude,
                heading,
                camera_pitch,
                camera_roll,
                speed
            ))

        connection.commit()
        print("13 simulated drone telemetry records inserted.")

    finally:
        connection.close()


if __name__ == "__main__":
    seed_drone_telemetry()
