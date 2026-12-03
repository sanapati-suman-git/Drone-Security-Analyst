
from agent.tools import summarize_video
import json

def test_video_summary():
    print("\nVIDEO SUMMARY TEST")
    print("=" * 45)

    result = summarize_video.invoke({
        "source_video": "drone_sample.mp4"
    })

    summary = json.loads(result)

    print("Source video:", summary["source_video"])
    print("Frames analyzed:", summary["total_frames_analyzed"])
    print("Time range:",
          summary["observation_start_seconds"],
          "to",
          summary["observation_end_seconds"])

    print("\nObjects detected:")
    print(summary["objects_detected"])

    print("\nActivities detected:")
    print(summary["activities_detected"])

    print("\nONE-SENTENCE SUMMARY:")
    print(summary["one_sentence_summary"])

    print("\nUncertainties:")
    print(summary["uncertainties"])

if __name__ == "__main__":
    test_video_summary()
