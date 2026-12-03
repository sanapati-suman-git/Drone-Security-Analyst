from fastapi import APIRouter, HTTPException, Query

from app.database import get_connection


router = APIRouter(prefix="/telemetry", tags=["Telemetry"])


@router.get("")
def list_telemetry(source_video: str = "drone_sample.mp4"):
    connection = get_connection()
    try:
        rows = connection.execute(
            "SELECT * FROM drone_telemetry WHERE source_video=? "
            "ORDER BY timestamp_seconds ASC",
            (source_video,),
        ).fetchall()
        return {
            "source_video": source_video,
            "data_type": "simulated",
            "placeholder_coordinates": True,
            "records": [dict(row) for row in rows],
        }
    finally:
        connection.close()


@router.get("/flight-path")
def flight_path(source_video: str = "drone_sample.mp4"):
    connection = get_connection()
    try:
        rows = connection.execute(
            "SELECT * FROM drone_telemetry WHERE source_video=? "
            "ORDER BY timestamp_seconds ASC",
            (source_video,),
        ).fetchall()
    finally:
        connection.close()
    if not rows:
        raise HTTPException(status_code=404, detail="No simulated telemetry found.")
    return {
        "source_video": source_video,
        "data_type": "simulated",
        "placeholder_coordinates": True,
        "flight_path": [dict(row) for row in rows],
    }
