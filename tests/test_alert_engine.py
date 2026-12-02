
from app.alert_engine import evaluate_observation

sample_observation = {
    "frame_id": 5,
    "timestamp_seconds": 10,
    "objects": ["Person", "Car", "SUV"],
    "people_count": 2,
    "activities": ["Person standing", "Person walking"],
    "uncertainties": ["Distant vehicles are unclear"]
}

alerts = evaluate_observation(sample_observation)

print("GENERATED SECURITY ALERTS")

for alert in alerts:
    print("\n", alert)
