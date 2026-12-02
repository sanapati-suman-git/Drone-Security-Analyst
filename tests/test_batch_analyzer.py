
from video_processing.batch_analyzer import analyze_extracted_frames

result = analyze_extracted_frames(
    frames_dir="extracted_frames",
    interval_seconds=2
)

print("\n========== SUMMARY ==========")

for observation in result["observations"]:
    print(
        f"\nFrame: {observation['frame_id']}"
        f"\nTimestamp: {observation['timestamp_seconds']} seconds"
        f"\nObjects: {observation['objects']}"
        f"\nActivities: {observation['activities']}"
    )
