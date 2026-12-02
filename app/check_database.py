
from app.database import get_connection

connection = get_connection()
cursor = connection.cursor()

# Check existing tables
tables = ["video_frames", "telemetry", "security_alerts"]

for table in tables:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"{table}: {count} records")

# Display original seeded video frames
print("\nSeeded Video Frames:")

cursor.execute("""
    SELECT frame_id, timestamp, location, objects
    FROM video_frames
    ORDER BY frame_id
""")

for row in cursor.fetchall():
    print(dict(row))

# Display actual Gemini-analyzed video observations
print("\nActual Video Observations:")

cursor.execute("""
    SELECT source_frame_id, timestamp_seconds,
           objects, activities
    FROM video_observations
    ORDER BY timestamp_seconds
""")




rows = cursor.fetchall()

for row in rows:
    print(dict(row))

print("\nTotal video observations:", len(rows))

connection.close()
