
import json
from pathlib import Path

from app.database import get_connection


# Resolve paths relative to the project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent

JSON_PATH = (
    PROJECT_ROOT
    / "processed_observations"
    / "video_observations.json"
)

SOURCE_VIDEO = "drone_sample.mp4"


def import_observations():

    if not JSON_PATH.exists():
        raise FileNotFoundError(
            f"Observation JSON not found: {JSON_PATH}"
        )

    # Read Gemini's analysis results
    with open(JSON_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

    observations = data["observations"]

    connection = get_connection()

    try:
        cursor = connection.cursor()

        for observation in observations:

            cursor.execute("""
                INSERT OR REPLACE INTO video_observations (
                    source_video,
                    source_frame_id,
                    timestamp_seconds,
                    objects,
                    people_count,
                    vehicles,
                    animals,
                    activities,
                    scene_description,
                    uncertainties,
                    image_path
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                SOURCE_VIDEO,
                observation["frame_id"],
                observation["timestamp_seconds"],
                json.dumps(observation["objects"]),
                observation.get("people_count"),
                json.dumps(observation["vehicles"]),
                json.dumps(observation["animals"]),
                json.dumps(observation["activities"]),
                observation["scene_description"],
                json.dumps(observation["uncertainties"]),
                observation["image_path"]
            ))

        connection.commit()

        print("Import completed successfully!")
        print(f"Total observations imported: {len(observations)}")

    finally:
        connection.close()


if __name__ == "__main__":
    import_observations()
