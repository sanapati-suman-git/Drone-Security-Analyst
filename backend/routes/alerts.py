import json

from fastapi import APIRouter, HTTPException, Query

from app.database import get_connection


router = APIRouter(prefix="/alerts", tags=["Alerts"])


@router.get("")
def list_alerts(
    severity: str = "",
    source_video: str = "",
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    connection = get_connection()
    try:
        clauses = []
        params = []
        if severity:
            clauses.append("LOWER(severity)=LOWER(?)")
            params.append(severity)
        if source_video:
            clauses.append("source_video=?")
            params.append(source_video)
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        params.extend([limit, offset])
        rows = connection.execute(
            f"SELECT * FROM video_alerts {where} "
            "ORDER BY timestamp_seconds ASC LIMIT ? OFFSET ?",
            params,
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


@router.get("/{alert_id}")
def get_alert(alert_id: int):
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT * FROM video_alerts WHERE alert_id=?",
            (alert_id,),
        ).fetchone()
    finally:
        connection.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Security alert not found.")
    item = dict(row)

    frame = None
    observation = None
    connection = get_connection()
    try:
        frame = connection.execute(
            "SELECT * FROM video_observations "
            "WHERE source_video=? AND source_frame_id=?",
            (item["source_video"], item["source_frame_id"]),
        ).fetchone()
        telemetry = connection.execute(
            """
            SELECT timestamp_seconds, latitude, longitude, altitude,
                   heading, camera_pitch, camera_roll, speed
            FROM drone_telemetry
            WHERE source_video=?
            ORDER BY ABS(timestamp_seconds - ?)
            LIMIT 1
            """,
            (item["source_video"], item["timestamp_seconds"]),
        ).fetchone()
    finally:
        connection.close()
    if frame:
        observation = dict(frame)
        for key in ("objects", "vehicles", "animals", "activities", "uncertainties"):
            observation[key] = json.loads(observation[key]) if observation[key] else []

    item["observation"] = observation
    item["simulated"] = item["source_video"] in {
        "restricted_test.mp4",
        "test_simulation.mp4",
    }
    item["telemetry"] = dict(telemetry) if telemetry else None
    item["telemetry_data_type"] = "simulated" if telemetry else None
    item["telemetry_available"] = telemetry is not None
    return item
