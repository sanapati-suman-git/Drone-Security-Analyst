
import cv2
from pathlib import Path


def extract_video_frames(video_path: str, output_dir: str, interval_seconds: int = 2):
    """
    Extract frames from a video at regular time intervals.

    Args:
        video_path: Path to the input video.
        output_dir: Folder where extracted frames will be saved.
        interval_seconds: Extract one frame every N seconds.

    Returns:
        List of dictionaries containing frame information.
    """

    video_path = Path(video_path)
    output_dir = Path(output_dir)

    if not video_path.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")

    output_dir.mkdir(parents=True, exist_ok=True)

    video = cv2.VideoCapture(str(video_path))

    if not video.isOpened():
        raise ValueError("Unable to open the video file.")

    fps = video.get(cv2.CAP_PROP_FPS)
    total_frames = int(video.get(cv2.CAP_PROP_FRAME_COUNT))

    if fps <= 0:
        video.release()
        raise ValueError("Invalid video FPS.")

    duration = total_frames / fps
    frame_interval = int(fps * interval_seconds)

    extracted_frames = []
    frame_number = 0
    saved_count = 0

    while True:
        success, frame = video.read()

        if not success:
            break

        if frame_number % frame_interval == 0:
            timestamp_seconds = frame_number / fps

            output_path = output_dir / f"frame_{saved_count:04d}.jpg"

            cv2.imwrite(str(output_path), frame)

            extracted_frames.append({
                "frame_id": saved_count,
                "timestamp_seconds": round(timestamp_seconds, 2),
                "image_path": str(output_path)
            })

            saved_count += 1

        frame_number += 1

    video.release()

    print(f"Video duration: {duration:.2f} seconds")
    print(f"FPS: {fps}")
    print(f"Total original frames: {total_frames}")
    print(f"Extracted frames: {saved_count}")

    return extracted_frames
