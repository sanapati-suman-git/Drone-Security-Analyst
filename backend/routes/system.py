import os
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter

from app.database import DB_PATH, get_connection
from backend.services.video_service import ensure_sample_video


router = APIRouter(tags=["System"])
PROJECT_ROOT = Path(__file__).resolve().parents[2]


@router.get("/health")
def health():
    try:
        connection = get_connection()
        connection.execute("SELECT 1").fetchone()
        connection.close()
        database_status = "Connected"
    except Exception as error:
        database_status = f"Error: {error}"

    return {
        "status": "healthy" if database_status == "Connected" else "degraded",
        "database": database_status,
        "gemini_configured": bool(os.getenv("GOOGLE_API_KEY")),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/dashboard/stats")
def dashboard_stats():
    ensure_sample_video()
    connection = get_connection()
    try:
        total_videos = connection.execute(
            "SELECT COUNT(*) FROM uploaded_videos"
        ).fetchone()[0]
        total_frames = connection.execute(
            "SELECT COUNT(*) FROM video_observations"
        ).fetchone()[0]
        successful_frames = total_frames
        people_count = 0
        vehicles_count = 0
        objects_rows = connection.execute(
            "SELECT objects, vehicles FROM video_observations"
        ).fetchall()
        import json

        for row in objects_rows:
            objects = json.loads(row["objects"])
            vehicles = json.loads(row["vehicles"]) if row["vehicles"] else []
            people_count += sum(
                1 for item in objects
                if str(item).lower() in {"person", "people", "pedestrian"}
            )
            vehicles_count += len(set(str(item) for item in vehicles))

        total_alerts = connection.execute(
            "SELECT COUNT(*) FROM video_alerts"
        ).fetchone()[0]
        high_alerts = connection.execute(
            "SELECT COUNT(*) FROM video_alerts WHERE LOWER(severity)=?",
            ("high",),
        ).fetchone()[0]

        object_counts = {}
        for row in objects_rows:
            for item in json.loads(row["objects"]):
                name = str(item)
                object_counts[name] = object_counts.get(name, 0) + 1

        severity_rows = connection.execute(
            "SELECT severity, COUNT(*) AS count FROM video_alerts GROUP BY severity"
        ).fetchall()

        recent_videos = [
            dict(row)
            for row in connection.execute(
                "SELECT video_id, original_name, status, created_at, total_frames "
                "FROM uploaded_videos ORDER BY created_at DESC LIMIT 5"
            ).fetchall()
        ]
        recent_observations = [
            dict(row)
            for row in connection.execute(
                "SELECT observation_id, source_video, source_frame_id, timestamp_seconds "
                "FROM video_observations ORDER BY observation_id DESC LIMIT 8"
            ).fetchall()
        ]
        recent_alerts = [
            dict(row)
            for row in connection.execute(
                "SELECT alert_id, source_video, source_frame_id, timestamp_seconds, "
                "rule, severity, message FROM video_alerts "
                "ORDER BY alert_id DESC LIMIT 8"
            ).fetchall()
        ]
    finally:
        connection.close()

    return {
        "total_videos": total_videos,
        "total_extracted_frames": successful_frames,
        "successful_analyses": successful_frames,
        "detected_people": people_count,
        "detected_vehicles": vehicles_count,
        "total_alerts": total_alerts,
        "high_severity_alerts": high_alerts,
        "object_counts": object_counts,
        "severity_counts": {
            row["severity"]: row["count"] for row in severity_rows
        },
        "recent_videos": recent_videos,
        "recent_observations": recent_observations,
        "recent_alerts": recent_alerts,
        "backend_status": "Connected",
        "database_status": "Connected",
    }


@router.get("/settings")
def settings():
    gemini_model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    return {
        "backend_status": "Connected",
        "database_status": "Connected",
        "database_path": str(DB_PATH.name),
        "gemini_configured": bool(os.getenv("GOOGLE_API_KEY")),
        "gemini_model": gemini_model,
        "frame_extraction_interval_seconds": 1,
        "project_root": str(PROJECT_ROOT.name),
        "application": "Drone Security Operations Platform",
    }
