
from agent.tools import get_video_timeline

result = get_video_timeline.invoke({
    "source_video": "drone_sample.mp4"
})

print("VIDEO TIMELINE")
print(result)
