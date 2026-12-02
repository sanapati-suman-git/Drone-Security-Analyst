
from app.database import get_connection

connection = get_connection()

query = """
SELECT COUNT(*) AS total
FROM video_alerts
WHERE rule = ?
"""

result = connection.execute(
    query,
    ("RESTRICTED_ZONE_ACTIVITY",)
).fetchone()

print("Restricted-zone alerts:", result["total"])

connection.close()
