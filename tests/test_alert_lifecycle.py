
from app.database import get_connection
from app.alert_engine import evaluate_observation

# Simulated restricted-zone observation
observation = {
    "frame_id": 99,
    "timestamp_seconds": 30.0,
    "location": "Server Room",
    "objects": ["Person"]
}

# Step 1: Evaluate observation
alerts = evaluate_observation(observation)

print("Generated alerts:", alerts)

# Step 2: Save alerts to database
connection = get_connection()
cursor = connection.cursor()

for alert in alerts:
    cursor.execute("""
        INSERT OR IGNORE INTO video_alerts (
            source_video,
            source_frame_id,
            timestamp_seconds,
            rule,
            severity,
            message
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        "test_simulation.mp4",
        alert["frame_id"],
        alert["timestamp_seconds"],
        alert["rule"],
        alert["severity"],
        alert["message"]
    ))

connection.commit()

# Step 3: Retrieve saved alert
rows = cursor.execute("""
    SELECT *
    FROM video_alerts
    WHERE source_video = ?
""", ("test_simulation.mp4",)).fetchall()

print("\nSaved alerts:")
for row in rows:
    print(dict(row))

connection.close()
