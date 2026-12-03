import json
import shutil
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

import cv2

from app.database import get_connection, initialize_database
from app.alert_engine import evaluate_observation
from app.camera_config import CAMERA_CONFIG
from video_processing.frame_analyzer import analyze_frame
from video_processing.video_ingestion import extract_video_frames


PROJECT_ROOT = Path(__file__).resolve().parents[2]
UPLOAD_DIR = PROJECT_ROOT / "uploads"
FRAME_ROOT = PROJECT_ROOT / "extracted_frames" / "uploads"
MAX_UPLOAD_BYTES = 500 * 1024 * 1024


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def ensure_sample_video():
    sample = PROJECT_ROOT / "sample_videos" / "drone_sample.mp4"
    if not sample.exists():
        return

    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT video_id FROM uploaded_videos WHERE source_video=?",
            ("drone_sample.mp4",),
        ).fetchone()
        if row:
            return

        now = utc_now()
        frame_count = connection.execute(
            "SELECT COUNT(*) FROM video_observations WHERE source_video=?",
            ("drone_sample.mp4",),
        ).fetchone()[0]
        connection.execute(
            """
            INSERT INTO uploaded_videos (
                video_id, source_video, original_name, stored_name, stored_path,
                frame_dir, observation_json_path, mime_type, file_size_bytes,
                duration_seconds, interval_seconds, status, stage, progress,
                total_frames, successful_analyses, failed_analyses,
                created_at, updated_at, completed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "drone_sample",
                "drone_sample.mp4",
                "drone_sample.mp4",
                "drone_sample.mp4",
                str(sample),
                str(PROJECT_ROOT / "extracted_frames"),
                str(PROJECT_ROOT / "processed_observations" / "video_observations.json"),
                "video/mp4",
                sample.stat().st_size,
                None,
                2,
                "Completed",
                "Completed",
                100,
                frame_count,
                frame_count,
                0,
                now,
                now,
                now,
            ),
        )
        connection.execute(
            """
            INSERT OR IGNORE INTO processing_jobs (
                job_id, video_id, status, stage, progress, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            ("job-drone_sample", "drone_sample", "Completed", "Completed", 100, now, now),
        )
        connection.commit()
    finally:
        connection.close()


def register_upload(original_name: str, content_type: str, data: bytes, interval_seconds: int):
    if len(data) > MAX_UPLOAD_BYTES:
        raise ValueError("Upload exceeds the 500 MB file-size limit.")

    safe_suffix = Path(original_name).suffix.lower()
    if safe_suffix != ".mp4":
        raise ValueError("Only MP4 video files are supported.")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    video_id = f"video-{uuid.uuid4().hex[:12]}"
    job_id = f"job-{uuid.uuid4().hex[:12]}"
    stored_name = f"{video_id}.mp4"
    stored_path = UPLOAD_DIR / stored_name
    stored_path.write_bytes(data)

    now = utc_now()
    connection = get_connection()
    try:
        connection.execute(
            """
            INSERT INTO uploaded_videos (
                video_id, source_video, original_name, stored_name, stored_path,
                mime_type, file_size_bytes, interval_seconds, status, stage,
                progress, total_frames, successful_analyses, failed_analyses,
                created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                video_id,
                stored_name,
                Path(original_name).name,
                stored_name,
                str(stored_path),
                content_type or "video/mp4",
                len(data),
                interval_seconds,
                "Uploaded",
                "Queued",
                0,
                0,
                0,
                0,
                now,
                now,
            ),
        )
        connection.execute(
            """
            INSERT INTO processing_jobs (
                job_id, video_id, status, stage, progress, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (job_id, video_id, "Queued", "Queued", 0, now, now),
        )
        connection.commit()
    finally:
        connection.close()

    thread = threading.Thread(
        target=process_video,
        args=(video_id, job_id),
        daemon=True,
        name=f"video-processing-{video_id}",
    )
    thread.start()
    return video_id, job_id


def update_job(video_id, job_id, status=None, stage=None, progress=None,
               error_details=None, **counts):
    now = utc_now()
    connection = get_connection()
    try:
        if status is not None:
            connection.execute(
                "UPDATE uploaded_videos SET status=?, updated_at=? WHERE video_id=?",
                (status, now, video_id),
            )
            connection.execute(
                "UPDATE processing_jobs SET status=?, updated_at=? WHERE job_id=?",
                (status, now, job_id),
            )
        if stage is not None:
            connection.execute(
                "UPDATE uploaded_videos SET stage=?, updated_at=? WHERE video_id=?",
                (stage, now, video_id),
            )
            connection.execute(
                "UPDATE processing_jobs SET stage=?, updated_at=? WHERE job_id=?",
                (stage, now, job_id),
            )
        if progress is not None:
            connection.execute(
                "UPDATE uploaded_videos SET progress=?, updated_at=? WHERE video_id=?",
                (progress, now, video_id),
            )
            connection.execute(
                "UPDATE processing_jobs SET progress=?, updated_at=? WHERE job_id=?",
                (progress, now, job_id),
            )
        if error_details is not None:
            connection.execute(
                "UPDATE uploaded_videos SET error_details=? WHERE video_id=?",
                (error_details, video_id),
            )
            connection.execute(
                "UPDATE processing_jobs SET error_details=? WHERE job_id=?",
                (error_details, job_id),
            )
        for column, value in counts.items():
            connection.execute(
                f"UPDATE uploaded_videos SET {column}=? WHERE video_id=?",
                (value, video_id),
            )
        connection.commit()
    finally:
        connection.close()


def process_video(video_id: str, job_id: str):
    connection = get_connection()
    try:
        row = connection.execute(
            "SELECT * FROM uploaded_videos WHERE video_id=?",
            (video_id,),
        ).fetchone()
    finally:
        connection.close()

    if row is None:
        return

    stored_path = Path(row["stored_path"])
    interval = row["interval_seconds"] or 1
    frame_dir = FRAME_ROOT / video_id
    frame_dir.mkdir(parents=True, exist_ok=True)

    update_job(video_id, job_id, status="Queued", stage="Queued", progress=2)

    try:
        video = cv2.VideoCapture(str(stored_path))
        fps = video.get(cv2.CAP_PROP_FPS)
        frame_count = int(video.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = frame_count / fps if fps > 0 else None
        video.release()

        connection = get_connection()
        try:
            connection.execute(
                "UPDATE uploaded_videos SET duration_seconds=?, frame_dir=?, updated_at=? WHERE video_id=?",
                (duration, str(frame_dir), utc_now(), video_id),
            )
            connection.commit()
        finally:
            connection.close()

        update_job(video_id, job_id, status="Processing", stage="Extracting frames", progress=10)
        frames = extract_video_frames(
            video_path=str(stored_path),
            output_dir=str(frame_dir),
            interval_seconds=interval,
            progress_callback=lambda progress: update_job(
                video_id,
                job_id,
                progress=round(10 + progress * 10, 1),
            ),
        )
        if not frames:
            raise ValueError("No readable frames could be extracted from this video.")
        update_job(
            video_id,
            job_id,
            stage="Analyzing frames",
            progress=20,
            total_frames=len(frames),
        )

        observations = []
        failures = []
        for index, frame in enumerate(frames):
            frame_id = frame["frame_id"]
            timestamp = frame["timestamp_seconds"]
            try:
                result = analyze_frame(
                    image_path=frame["image_path"],
                    timestamp_seconds=timestamp,
                )
                result["frame_id"] = frame_id
                result["image_path"] = frame["image_path"]
                observations.append(result)
            except Exception as error:
                failures.append({
                    "frame_id": frame_id,
                    "timestamp_seconds": timestamp,
                    "error": str(error),
                })

            progress = 20 + (70 * (index + 1) / max(len(frames), 1))
            update_job(
                video_id,
                job_id,
                progress=round(progress, 1),
                successful_analyses=len(observations),
                failed_analyses=len(failures),
            )

        json_path = PROJECT_ROOT / "processed_observations" / f"{video_id}.json"
        json_path.parent.mkdir(parents=True, exist_ok=True)
        with open(json_path, "w", encoding="utf-8") as output:
            json.dump({
                "video_id": video_id,
                "source_video": row["stored_name"],
                "total_frames": len(frames),
                "successful_analyses": len(observations),
                "failed_analyses": len(failures),
                "observations": observations,
                "failed_frames": failures,
            }, output, indent=4, ensure_ascii=False)

        connection = get_connection()
        try:
            for observation in observations:
                connection.execute(
                    """
                    INSERT OR REPLACE INTO video_observations (
                        source_video, source_frame_id, timestamp_seconds,
                        objects, people_count, vehicles, animals, activities,
                        scene_description, uncertainties, image_path
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        row["stored_name"],
                        observation["frame_id"],
                        observation["timestamp_seconds"],
                        json.dumps(observation.get("objects", [])),
                        observation.get("people_count"),
                        json.dumps(observation.get("vehicles", [])),
                        json.dumps(observation.get("animals", [])),
                        json.dumps(observation.get("activities", [])),
                        observation.get("scene_description", ""),
                        json.dumps(observation.get("uncertainties", [])),
                        observation["image_path"],
                    ),
                )

            for failure in failures:
                connection.execute(
                    """
                    INSERT OR REPLACE INTO frame_processing_failures (
                        video_id, frame_id, timestamp_seconds, error, created_at
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        video_id,
                        failure["frame_id"],
                        failure["timestamp_seconds"],
                        failure["error"],
                        utc_now(),
                    ),
                )
            connection.commit()
        finally:
            connection.close()

        update_job(video_id, job_id, stage="Generating alerts", progress=92)
        camera_location = "Uploaded Video Area"
        alerts_generated = 0
        if CAMERA_CONFIG.get(row["stored_name"]):
            pass

        connection = get_connection()
        try:
            for observation in observations:
                alert_observation = {
                    "frame_id": observation["frame_id"],
                    "timestamp_seconds": observation["timestamp_seconds"],
                    "location": camera_location,
                    "objects": observation.get("objects", []),
                }
                for alert in evaluate_observation(alert_observation):
                    connection.execute(
                        """
                        INSERT OR IGNORE INTO video_alerts (
                            source_video, source_frame_id, timestamp_seconds,
                            rule, severity, message
                        ) VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            row["stored_name"],
                            alert["frame_id"],
                            alert["timestamp_seconds"],
                            alert["rule"],
                            alert["severity"],
                            alert["message"],
                        ),
                    )
                    alerts_generated += connection.total_changes
            connection.commit()
        finally:
            connection.close()

        final_status = "Completed with errors" if failures else "Completed"
        connection = get_connection()
        try:
            now = utc_now()
            connection.execute(
                """
                UPDATE uploaded_videos
                SET observation_json_path=?, status=?, stage=?, progress=?,
                    successful_analyses=?, failed_analyses=?, total_frames=?,
                    completed_at=?, updated_at=?
                WHERE video_id=?
                """,
                (
                    str(json_path),
                    final_status,
                    final_status,
                    100,
                    len(observations),
                    len(failures),
                    len(frames),
                    now,
                    now,
                    video_id,
                ),
            )
            connection.execute(
                """
                UPDATE processing_jobs
                SET status=?, stage=?, progress=?, updated_at=?
                WHERE job_id=?
                """,
                (final_status, final_status, 100, now, job_id),
            )
            connection.commit()
        finally:
            connection.close()
    except Exception as error:
        update_job(
            video_id,
            job_id,
            status="Failed",
            stage="Failed",
            progress=100,
            error_details=str(error),
        )
