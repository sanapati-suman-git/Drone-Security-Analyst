
from app.database import get_connection

connection = get_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT
        source_frame_id,
        timestamp_seconds,
        rule,
        severity,
        message
    FROM video_alerts
    WHERE source_video = ?
    ORDER BY timestamp_seconds, alert_id
""", ("drone_sample.mp4",))

alerts = cursor.fetchall()

print("\nSAVED VIDEO ALERTS")
print("Total alerts:", len(alerts))

for alert in alerts:
    print("\nFrame:", alert["source_frame_id"])
    print("Timestamp:", alert["timestamp_seconds"], "seconds")
    print("Rule:", alert["rule"])
    print("Severity:", alert["severity"])
    print("Message:", alert["message"])

connection.close()
