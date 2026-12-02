from video_processing.frame_analyzer import analyze_frame

result = analyze_frame(
    image_path="extracted_frames/frame_0000.jpg",
    timestamp_seconds=0
)

print("\nStructured Gemini Observation:")
print(result)

print("\nDetected objects:", result["objects"])
print("Activities:", result["activities"])