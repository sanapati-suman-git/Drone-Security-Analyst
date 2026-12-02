
from app.database import get_connection

connection = get_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT rule, severity, COUNT(*) AS total
    FROM video_alerts
    WHERE source_video = ?
    GROUP BY rule, severity
    ORDER BY rule
""", ("drone_sample.mp4",))

rows = cursor.fetchall()

print("\nALERT SUMMARY")

grand_total = 0

for row in rows:
    print(
        f"{row['rule']} | "
        f"{row['severity']} | "
        f"{row['total']}"
    )
    grand_total += row["total"]

print("\nTOTAL ALERTS:", grand_total)

connection.close()
