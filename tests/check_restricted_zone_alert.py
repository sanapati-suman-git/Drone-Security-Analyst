from app.database import get_connection

connection = get_connection()

try:
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM video_alerts
        WHERE source_video = ?
        ORDER BY alert_id DESC
    """, ("restricted_test.mp4",))

    alerts = cursor.fetchall()

    print("\nRESTRICTED ZONE ALERTS")
    print("Total alerts:", len(alerts))

    for alert in alerts:
        print(dict(alert))

finally:
    connection.close()