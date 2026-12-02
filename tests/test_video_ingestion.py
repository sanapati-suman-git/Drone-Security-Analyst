from video_processing.video_ingestion import extract_video_frames

frames = extract_video_frames(
    video_path="sample_videos/drone_sample.mp4",
    output_dir="extracted_frames",
    interval_seconds=2
)

for frame in frames:
    print(frame)