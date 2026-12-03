import json
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile, Query
from fastapi.responses import FileResponse

from app.database import get_connection
from backend.services.video_service import (
    ensure_sample_video,
    register_upload,
)


router = APIRouter(prefix="/videos", tags=["Videos"])
PROJECT_ROOT = Path(__file__).resolve().parents[2]


@router.post("/upload")
async def upload_video(
    file: UploadFile = File(...),
    interval_seconds: int = Query(default=1, ge=1, le=60),
):
    if not file.filename or Path(file.filename).suffix.lower() != ".mp4":
        raise HTTPException(status_code=400, detail="Only MP4 video files are supported.")

    data = await file.read()
    try:
        video_id, job_id = register_upload(
            file.filename,
            file.content_type or "video/mp4",
            data,
            interval_seconds,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    return {
        "video_id": video_id,
        "job_id": job_id,
        "status": "Uploaded",
        "message": "Video uploaded and queued for processing.",
    }


@router.get("")
def list_videos(
    search: str = "",
    status: str = "",
    sort: str = "newest",
):
    ensure_sample_video()
    connection = get_connection()
    try:
        clauses = []
        params = []
        if search:
            clauses.append("(LOWER(original_name) LIKE ?)")
            params.append(f"%{search.lower()}%")
        if status:
            clauses.append("LOWER(status)=?")
            params.append(status.lower())

        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        order = "created_at ASC" if sort == "oldest" else "created_at DESC"
        rows = connection.execute(
            f"SELECT * FROM uploaded_videos {where} ORDER BY {order}",
            params,
        ).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["thumbnail_url"] = (
                f"/videos/{item['video_id']}/frames/0/image"
                if item["successful_analyses"] > 0
                else None
            )
            item["video_url"] = f"/api/videos/{item['video_id']}/preview" if item["video_id"] != "drone_sample" else None
            result.append(item)
        return result
    finally:
        connection.close()


@router.get("/{video_id}")
def get_video(video_id: str):
    ensure_sample_video()
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT * FROM uploaded_videos WHERE video_id=?",
            (video_id,),
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Video not found.")
        return dict(row)
    finally:
        connection.close()


@router.get("/{video_id}/status")
def video_status(video_id: str):
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT * FROM uploaded_videos WHERE video_id=?",
            (video_id,),
        ).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Video not found.")
        job = connection.execute(
            "SELECT * FROM processing_jobs WHERE video_id=? ORDER BY created_at DESC LIMIT 1",
            (video_id,),
        ).fetchone()
        return {
            "video_id": video_id,
            "status": row["status"],
            "stage": row["stage"],
            "progress": row["progress"],
            "total_frames": row["total_frames"],
            "successful_analyses": row["successful_analyses"],
            "failed_analyses": row["failed_analyses"],
            "error_details": row["error_details"],
            "job": dict(job) if job else None,
        }
    finally:
        connection.close()


@router.get("/{video_id}/observations")
def video_observations(video_id: str, limit: int = Query(100, ge=1, le=1000)):
    ensure_sample_video()
    connection = get_connection()
    try:
        video = connection.execute(
            "SELECT * FROM uploaded_videos WHERE video_id=?",
            (video_id,),
        ).fetchone()
        if video is None:
            raise HTTPException(status_code=404, detail="Video not found.")
        rows = connection.execute(
            """
            SELECT * FROM video_observations
            WHERE source_video=?
            ORDER BY timestamp_seconds ASC LIMIT ?
            """,
            (video["source_video"], limit),
        ).fetchall()
        observations = []
        for row in rows:
            item = dict(row)
            item["objects"] = json.loads(item["objects"])
            item["vehicles"] = json.loads(item["vehicles"])
            item["animals"] = json.loads(item["animals"])
            item["activities"] = json.loads(item["activities"])
            item["uncertainties"] = json.loads(item["uncertainties"])
            observations.append(item)
        return observations
    finally:
        connection.close()


@router.get("/{video_id}/summary")
def video_summary(video_id: str):
    ensure_sample_video()
    connection = get_connection()
    try:
        video = connection.execute(
            "SELECT * FROM uploaded_videos WHERE video_id=?",
            (video_id,),
        ).fetchone()
        if video is None:
            raise HTTPException(status_code=404, detail="Video not found.")
        rows = connection.execute(
            """
            SELECT * FROM video_observations
            WHERE source_video=? ORDER BY timestamp_seconds ASC
            """,
            (video["source_video"],),
        ).fetchall()
    finally:
        connection.close()

    if not rows:
        raise HTTPException(status_code=404, detail="No observations found for this video.")

    objects = set()
    activities = set()
    uncertainties = []
    for row in rows:
        objects.update(json.loads(row["objects"]))
        activities.update(json.loads(row["activities"]))
        uncertainties.extend(json.loads(row["uncertainties"]))

    first = rows[0]["timestamp_seconds"]
    last = rows[-1]["timestamp_seconds"]
    return {
        "video_id": video_id,
        "video_name": video["original_name"],
        "source_video": video["source_video"],
        "total_frames_analyzed": len(rows),
        "observation_start_seconds": first,
        "observation_end_seconds": last,
        "objects_detected": sorted(objects),
        "activities_detected": sorted(activities),
        "one_sentence_summary": (
            f"The video contains {len(rows)} analyzed frames covering "
            f"{first} to {last} seconds, with detections including "
            f"{', '.join(sorted(objects)) or 'no identified objects'}."
        ),
        "uncertainties": uncertainties,
        "data_source": "stored AI-generated frame observations",
        "summary_type": "Stored observations",
    }


@router.get("/{video_id}/frames/{frame_id}/image")
def frame_image(video_id: str, frame_id: int):
    ensure_sample_video()
    connection = get_connection()
    try:
        video = connection.execute(
            "SELECT * FROM uploaded_videos WHERE video_id=?",
            (video_id,),
        ).fetchone()
        if video is None:
            raise HTTPException(status_code=404, detail="Video not found.")
        row = connection.execute(
            """
            SELECT image_path FROM video_observations
            WHERE source_video=? AND source_frame_id=?
            """,
            (video["source_video"], frame_id),
        ).fetchone()
    finally:
        connection.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Frame observation not found.")

    image_path = (PROJECT_ROOT / row["image_path"]).resolve() if not Path(row["image_path"]).is_absolute() else Path(row["image_path"]).resolve()
    allowed_roots = (
        (PROJECT_ROOT / "extracted_frames").resolve(),
        (PROJECT_ROOT / "uploads").resolve(),
    )
    if not image_path.is_file() or not any(
        str(image_path).startswith(str(root) + "\\") or str(image_path).startswith(str(root) + "/")
        for root in allowed_roots
    ):
        raise HTTPException(status_code=404, detail="Frame image not found.")
    return FileResponse(image_path, media_type="image/jpeg")


@router.get("/{video_id}/preview")
def preview_video(video_id: str):
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT * FROM uploaded_videos WHERE video_id=?",
            (video_id,),
        ).fetchone()
    finally:
        connection.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Video not found.")
    path = Path(row["stored_path"])
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Video file not found.")
    return FileResponse(path, media_type="video/mp4")
