import json
from pathlib import Path
from fastapi.responses import FileResponse

from fastapi import APIRouter, HTTPException, Query

from app.database import get_connection


router = APIRouter(prefix="/observations", tags=["Observations"])


@router.get("")
def list_observations(
    source_video: str = "",
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    connection = get_connection()
    try:
        if source_video:
            rows = connection.execute(
                "SELECT * FROM video_observations WHERE source_video=? "
                "ORDER BY timestamp_seconds ASC LIMIT ? OFFSET ?",
                (source_video, limit, offset),
            ).fetchall()
        else:
            rows = connection.execute(
                "SELECT * FROM video_observations "
                "ORDER BY timestamp_seconds ASC LIMIT ? OFFSET ?",
                (limit, offset),
            ).fetchall()
        return [_serialize(row) for row in rows]
    finally:
        connection.close()


@router.get("/{observation_id}")
def get_observation(observation_id: int):
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT * FROM video_observations WHERE observation_id=?",
            (observation_id,),
        ).fetchone()
    finally:
        connection.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Observation not found.")
    return _serialize(row)


@router.get("/{observation_id}/image")
def observation_image(observation_id: int):
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT image_path FROM video_observations WHERE observation_id=?",
            (observation_id,),
        ).fetchone()
    finally:
        connection.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Observation not found.")

    project_root = Path(__file__).resolve().parents[2]
    image_path = Path(row["image_path"])
    if not image_path.is_absolute():
        image_path = (project_root / image_path).resolve()
    allowed_root = (project_root / "extracted_frames").resolve()
    if not image_path.is_file() or not (
        str(image_path).startswith(str(allowed_root) + "\\")
        or str(image_path).startswith(str(allowed_root) + "/")
    ):
        raise HTTPException(status_code=404, detail="Frame image not found.")
    return FileResponse(image_path, media_type="image/jpeg")


def _serialize(row):
    item = dict(row)
    for key in ("objects", "vehicles", "animals", "activities", "uncertainties"):
        item[key] = json.loads(item[key]) if item[key] else []
    return item
