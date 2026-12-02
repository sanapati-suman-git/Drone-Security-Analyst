
from app.database import initialize_database, get_connection

initialize_database()

connection = get_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table'
    AND name = 'video_alerts'
""")

result = cursor.fetchone()

if result:
    print("SUCCESS: video_alerts table created")
else:
    print("ERROR: video_alerts table not found")

connection.close()
