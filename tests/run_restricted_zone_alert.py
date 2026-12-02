from app.database import initialize_database
from app.process_video_alerts import process_video_alerts

if __name__ == "__main__":
    initialize_database()

    processed, generated = process_video_alerts(
        "restricted_test.mp4"
    )

    print("\nRESTRICTED ZONE TEST COMPLETE")
    print("Observations processed:", processed)
    print("New alerts generated:", generated)