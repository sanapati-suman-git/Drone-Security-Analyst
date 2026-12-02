import json
from app.database import get_connection, initialize_database


def create_test_observation():
    initialize_database()

    connection = get_connection()

    try:
        cursor = connection.cursor()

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
            "restricted_test.mp4",
            1,
            5.0,
            json.dumps(["Person"]),
            1,
            json.dumps([]),
            json.dumps([]),
            json.dumps(["Standing"]),
            "A person detected inside the Server Room.",
            json.dumps([]),
            "simulated_frame_001.jpg"
        ))

        connection.commit()
        print("Simulated restricted-zone observation inserted.")

    finally:
        connection.close()


if __name__ == "__main__":
    create_test_observation()