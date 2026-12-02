
from app.camera_config import CAMERA_CONFIG

video_name = "drone_sample.mp4"

camera = CAMERA_CONFIG.get(video_name)

if camera:
    print("CAMERA CONFIGURATION FOUND")
    print("Camera ID:", camera["camera_id"])
    print("Camera Name:", camera["camera_name"])
    print("Location:", camera["location"])
    print("Restricted Zone:", camera["restricted_zone"])
else:
    print("Camera configuration not found")
