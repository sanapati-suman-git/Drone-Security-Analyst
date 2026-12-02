
from app.alert_engine import evaluate_observation

# Test 1: Person inside a restricted zone
observation_1 = {
    "frame_id": 5,
    "timestamp_seconds": 10,
    "location": "Server Room",
    "objects": ["Person", "Car"]
}

# Test 2: Person in a normal parking area
observation_2 = {
    "frame_id": 6,
    "timestamp_seconds": 12,
    "location": "Parking Area",
    "objects": ["Person", "Car"]
}

# Test 3: No monitored object in restricted zone
observation_3 = {
    "frame_id": 7,
    "timestamp_seconds": 14,
    "location": "Server Room",
    "objects": ["Tree", "Building"]
}

for number, observation in enumerate(
    [observation_1, observation_2, observation_3], start=1
):
    alerts = evaluate_observation(observation)

    print(f"\nTEST {number}")
    print("Generated alerts:", len(alerts))

    for alert in alerts:
        print(alert)
