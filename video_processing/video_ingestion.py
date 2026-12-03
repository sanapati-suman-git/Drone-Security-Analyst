
import cv2
from pathlib import Path
from typing import Callable


def extract_video_frames(
    video_path: str,
    output_dir: str,
    interval_seconds: int = 1,
    progress_callback: Callable[[float], None] | None = None,
):
    """
    Extract frames from a video at regular time intervals.

    Args:
        video_path: Path to the input video.
        output_dir: Folder where extracted frames will be saved.
        interval_seconds: Extract one frame every N seconds.
        progress_callback: Optional callback receiving extraction progress from 0 to 1.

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
    if interval_seconds <= 0:
        video.release()
        raise ValueError("Frame extraction interval must be greater than zero.")
    if total_frames <= 0:
        video.release()
        raise ValueError("Video contains no frames.")

    frame_interval = max(1, int(fps * interval_seconds))
    sample_count = (total_frames + frame_interval - 1) // frame_interval
    callback_interval = max(1, sample_count // 50)

    extracted_frames = []
    try:
        for sample_index, frame_number in enumerate(
            range(0, total_frames, frame_interval)
        ):
            video.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            success, frame = video.read()
            if not success:
                if progress_callback and (
                    (sample_index + 1) % callback_interval == 0
                    or sample_index + 1 == sample_count
                ):
                    progress_callback((sample_index + 1) / sample_count)
                continue

            frame_id = len(extracted_frames)
            timestamp_seconds = frame_number / fps
            output_path = output_dir / f"frame_{frame_id:04d}.jpg"
            if not cv2.imwrite(str(output_path), frame):
                raise OSError(f"Unable to save extracted frame: {output_path}")

            extracted_frames.append({
                "frame_id": frame_id,
                "timestamp_seconds": round(timestamp_seconds, 2),
                "image_path": str(output_path)
            })

            if progress_callback and (
                (sample_index + 1) % callback_interval == 0
                or sample_index + 1 == sample_count
            ):
                progress_callback((sample_index + 1) / sample_count)
    finally:
        video.release()

    print(f"Video duration: {duration:.2f} seconds")
    print(f"FPS: {fps}")
    print(f"Total original frames: {total_frames}")
    print(f"Extracted frames: {len(extracted_frames)}")

    return extracted_frames
