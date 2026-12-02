
import json

from app.database import get_connection, initialize_database
from app.alert_engine import evaluate_observation
from app.camera_config import CAMERA_CONFIG


def process_video_alerts(source_video):
    """
    Read video observations from SQLite,
    evaluate security rules, and store generated alerts.
    """

    camera_info = CAMERA_CONFIG.get(source_video)

    if camera_info is None:
        raise ValueError(
            f"No camera configuration found for: {source_video}"
        )

    location = camera_info.get("location")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM video_observations
            WHERE source_video = ?
            ORDER BY timestamp_seconds ASC
        """, (source_video,))

        rows = cursor.fetchall()

        observations_processed = 0
        alerts_generated = 0

        for row in rows:

            observation = {
                "frame_id": row["source_frame_id"],
                "timestamp_seconds": row["timestamp_seconds"],
                "location": location,
                "objects": json.loads(row["objects"]),
                "people_count": row["people_count"],
                "activities": json.loads(row["activities"]),
                "uncertainties": json.loads(row["uncertainties"])
            }

            alerts = evaluate_observation(observation)

            observations_processed += 1

            for alert in alerts:
                cursor.execute("""
                    INSERT OR IGNORE INTO video_alerts (
                        source_video,
                        source_frame_id,
                        timestamp_seconds,
                        rule,
                        severity,
                        message
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    source_video,
                    alert["frame_id"],
                    alert["timestamp_seconds"],
                    alert["rule"],
                    alert["severity"],
                    alert["message"]
                ))

                if cursor.rowcount > 0:
                    alerts_generated += 1

        connection.commit()

        return observations_processed, alerts_generated

    finally:
        connection.close()


if __name__ == "__main__":

    initialize_database()

    video_name = "drone_sample.mp4"

    processed, generated = process_video_alerts(video_name)

    print("\nVIDEO ALERT PROCESSING COMPLETE")
    print("Observations processed:", processed)
    print("New alerts generated:", generated)
