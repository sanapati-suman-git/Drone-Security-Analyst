
import json
from pathlib import Path

from video_processing.frame_analyzer import analyze_frame


def analyze_extracted_frames(
    frames_dir: str,
    interval_seconds: int = 2,
    output_file: str = "processed_observations/video_observations.json"
):
    """
    Analyse all extracted video frames using Gemini Vision
    and save the structured observations as JSON.
    """

    frames_dir = Path(frames_dir)
    output_file = Path(output_file)

    if not frames_dir.exists():
        raise FileNotFoundError(
            f"Frames directory not found: {frames_dir}"
        )

    image_files = sorted(frames_dir.glob("frame_*.jpg"))

    if not image_files:
        raise ValueError("No extracted JPG frames found.")

    output_file.parent.mkdir(parents=True, exist_ok=True)

    observations = []
    failed_frames = []

    total_frames = len(image_files)

    for index, image_path in enumerate(image_files, start=1):

        frame_id = int(image_path.stem.split("_")[-1])
        timestamp = frame_id * interval_seconds

        print(
            f"\nAnalysing frame {index}/{total_frames} "
            f"| Timestamp: {timestamp}s"
        )

        try:
            result = analyze_frame(
                image_path=str(image_path),
                timestamp_seconds=timestamp
            )

            result["frame_id"] = frame_id
            result["image_path"] = str(image_path)

            observations.append(result)

            print("Analysis successful.")

        except Exception as error:
            failed_frames.append({
                "frame_id": frame_id,
                "timestamp_seconds": timestamp,
                "error": str(error)
            })

            print(f"Analysis failed: {error}")

        # Save progress after every frame
        output_data = {
            "total_frames": total_frames,
            "successful_analyses": len(observations),
            "failed_analyses": len(failed_frames),
            "observations": observations,
            "failed_frames": failed_frames
        }

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(output_data, file, indent=4, ensure_ascii=False)

    print("\n========== BATCH ANALYSIS COMPLETE ==========")
    print(f"Total frames: {total_frames}")
    print(f"Successful analyses: {len(observations)}")
    print(f"Failed analyses: {len(failed_frames)}")
    print(f"Results saved to: {output_file}")

    return output_data
