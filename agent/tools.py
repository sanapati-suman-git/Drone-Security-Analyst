
import json
from langchain_core.tools import tool
from app.database import get_connection


# --------------------------------
# TOOL 1: SEARCH VIDEO FRAMES
# --------------------------------

@tool
def search_frames(query: str) -> str:
    """Search video frames by object, location, or description."""
    connection = get_connection()

    try:
        cursor = connection.cursor()
        search_term = f"%{query.lower()}%"

        cursor.execute("""
            SELECT frame_id, timestamp, location, objects, description
            FROM video_frames
            WHERE LOWER(location) LIKE ?
               OR LOWER(objects) LIKE ?
               OR LOWER(description) LIKE ?
            ORDER BY timestamp
        """, (search_term, search_term, search_term))

        results = []

        for row in cursor.fetchall():
            results.append({
                "frame_id": row["frame_id"],
                "timestamp": row["timestamp"],
                "location": row["location"],
                "objects": json.loads(row["objects"]),
                "description": row["description"]
            })

        return json.dumps(results, indent=2)

    finally:
        connection.close()


# --------------------------------
# TOOL 2: SEARCH SECURITY EVENTS
# --------------------------------

@tool
def search_events(object_type: str) -> str:
    """Find security observations involving a person, vehicle, or object."""
    connection = get_connection()

    try:
        cursor = connection.cursor()
        search_term = f"%{object_type.lower()}%"

        cursor.execute("""
            SELECT frame_id, timestamp, location, objects, description
            FROM video_frames
            WHERE LOWER(objects) LIKE ?
            ORDER BY timestamp
        """, (search_term,))

        results = []

        for row in cursor.fetchall():
            results.append({
                "frame_id": row["frame_id"],
                "timestamp": row["timestamp"],
                "location": row["location"],
                "objects": json.loads(row["objects"]),
                "description": row["description"]
            })

        return json.dumps(results, indent=2)

    finally:
        connection.close()


# --------------------------------
# TOOL 3: GET LEGACY TELEMETRY
# --------------------------------

@tool
def get_telemetry(location: str) -> str:
    """Retrieve legacy telemetry records by location."""
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT timestamp, location, altitude
            FROM telemetry
            WHERE LOWER(location) LIKE ?
            ORDER BY timestamp
        """, (f"%{location.lower()}%",))

        results = [dict(row) for row in cursor.fetchall()]
        return json.dumps(results, indent=2)

    finally:
        connection.close()


# --------------------------------
# TOOL 4: GET SECURITY ALERTS
# --------------------------------

@tool
def get_alerts(severity: str = "all") -> str:
    """Retrieve security alerts, optionally filtered by severity."""
    connection = get_connection()

    try:
        cursor = connection.cursor()

        if severity.lower() == "all":
            cursor.execute("""
                SELECT alert_id, timestamp, location, severity, message
                FROM security_alerts
                ORDER BY timestamp
            """)
        else:
            cursor.execute("""
                SELECT alert_id, timestamp, location, severity, message
                FROM security_alerts
                WHERE LOWER(severity) = ?
                ORDER BY timestamp
            """, (severity.lower(),))

        results = [dict(row) for row in cursor.fetchall()]
        return json.dumps(results, indent=2)

    finally:
        connection.close()


# --------------------------------
# TOOL 5: SUMMARIZE ACTIVITY
# --------------------------------

@tool
def summarize_activity(location: str) -> str:
    """Summarize recorded security observations at a location."""
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT frame_id, timestamp, location, objects, description
            FROM video_frames
            WHERE LOWER(location) LIKE ?
            ORDER BY timestamp
        """, (f"%{location.lower()}%",))

        results = []

        for row in cursor.fetchall():
            results.append({
                "frame_id": row["frame_id"],
                "timestamp": row["timestamp"],
                "location": row["location"],
                "objects": json.loads(row["objects"]),
                "description": row["description"]
            })

        if not results:
            return "No recorded activity found at this location."

        summary = {
            "location": location,
            "total_observations": len(results),
            "observations": results
        }

        return json.dumps(summary, indent=2)

    finally:
        connection.close()


# --------------------------------
# TOOL 6: GET VEHICLE TIMELINE
# --------------------------------

@tool
def get_vehicle_timeline(vehicle_name: str) -> str:
    """Retrieve chronological sightings of a vehicle."""
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT frame_id, timestamp, location, objects, description
            FROM video_frames
            WHERE LOWER(objects) LIKE ?
            ORDER BY timestamp
        """, (f"%{vehicle_name.lower()}%",))

        results = []

        for row in cursor.fetchall():
            results.append({
                "frame_id": row["frame_id"],
                "timestamp": row["timestamp"],
                "location": row["location"],
                "description": row["description"]
            })

        if not results:
            return "No sightings found for this vehicle."

        timeline = {
            "vehicle": vehicle_name,
            "total_sightings": len(results),
            "timeline": results
        }

        return json.dumps(timeline, indent=2)

    finally:
        connection.close()


# --------------------------------
# TOOL 7: GET SECURITY CONTEXT
# --------------------------------

@tool
def get_security_context(object_name: str) -> str:
    """Retrieve legacy video observations and matching legacy telemetry."""
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT frame_id, timestamp, location, objects, description
            FROM video_frames
            WHERE LOWER(objects) LIKE ?
            ORDER BY timestamp
        """, (f"%{object_name.lower()}%",))

        frames = cursor.fetchall()
        results = []

        for frame in frames:
            cursor.execute("""
                SELECT timestamp, location, altitude
                FROM telemetry
                WHERE timestamp = ? AND location = ?
            """, (frame["timestamp"], frame["location"]))

            telemetry_rows = cursor.fetchall()

            telemetry_data = [
                {
                    "timestamp": row["timestamp"],
                    "location": row["location"],
                    "altitude": row["altitude"]
                }
                for row in telemetry_rows
            ]

            results.append({
                "object": object_name,
                "frame_id": frame["frame_id"],
                "timestamp": frame["timestamp"],
                "video_location": frame["location"],
                "description": frame["description"],
                "telemetry": telemetry_data
            })

        if not results:
            return "No video observations found for this object."

        return json.dumps(results, indent=2)

    finally:
        connection.close()


# --------------------------------
# TOOL 8: GENERATE INCIDENT REPORT
# --------------------------------

@tool
def get_incident_report(location: str, object_type: str) -> str:
    """Generate an incident report from alerts, frames, and legacy telemetry."""
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT alert_id, timestamp, location, severity, message
            FROM security_alerts
            WHERE LOWER(location) LIKE ?
              AND LOWER(message) LIKE ?
            ORDER BY timestamp
        """, (
            f"%{location.lower()}%",
            f"%{object_type.lower()}%"
        ))

        alerts = [
            {
                "alert_id": row["alert_id"],
                "timestamp": row["timestamp"],
                "location": row["location"],
                "severity": row["severity"],
                "message": row["message"]
            }
            for row in cursor.fetchall()
        ]

        cursor.execute("""
            SELECT frame_id, timestamp, location, objects, description
            FROM video_frames
            WHERE LOWER(location) LIKE ?
              AND LOWER(objects) LIKE ?
            ORDER BY timestamp
        """, (
            f"%{location.lower()}%",
            f"%{object_type.lower()}%"
        ))

        frames = cursor.fetchall()
        observations = []

        for frame in frames:
            cursor.execute("""
                SELECT timestamp, location, altitude
                FROM telemetry
                WHERE timestamp = ? AND location = ?
            """, (frame["timestamp"], frame["location"]))

            telemetry_rows = cursor.fetchall()

            telemetry_data = [
                {
                    "timestamp": row["timestamp"],
                    "location": row["location"],
                    "altitude": row["altitude"]
                }
                for row in telemetry_rows
            ]

            observations.append({
                "frame_id": frame["frame_id"],
                "timestamp": frame["timestamp"],
                "location": frame["location"],
                "objects": json.loads(frame["objects"]),
                "description": frame["description"],
                "telemetry": telemetry_data
            })

        report = {
            "location": location,
            "object_type": object_type,
            "total_alerts": len(alerts),
            "total_observations": len(observations),
            "alerts": alerts,
            "observations": observations
        }

        return json.dumps(report, indent=2)

    finally:
        connection.close()


# --------------------------------
# TOOL 9: SEARCH VIDEO OBSERVATIONS
# --------------------------------

@tool
def search_video_observations(query: str) -> str:
    """Search actual video observations by object, activity, or keyword."""
    connection = get_connection()

    try:
        cursor = connection.cursor()
        search_term = f"%{query}%"

        cursor.execute("""
            SELECT
                source_frame_id,
                timestamp_seconds,
                objects,
                activities,
                scene_description,
                uncertainties
            FROM video_observations
            WHERE objects LIKE ?
               OR activities LIKE ?
               OR scene_description LIKE ?
            ORDER BY timestamp_seconds
        """, (search_term, search_term, search_term))

        rows = cursor.fetchall()

        if not rows:
            return f"No video observations found for: {query}"

        results = []

        for row in rows:
            results.append({
                "frame_id": row["source_frame_id"],
                "timestamp_seconds": row["timestamp_seconds"],
                "objects": json.loads(row["objects"]),
                "activities": json.loads(row["activities"]),
                "scene_description": row["scene_description"],
                "uncertainties": json.loads(row["uncertainties"])
            })

        return json.dumps(results, indent=2)

    finally:
        connection.close()


# --------------------------------
# TOOL 10: GET VIDEO TIMELINE
# --------------------------------

@tool
def get_video_timeline(source_video: str) -> str:
    """Retrieve all observations from a video in chronological order."""
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                source_frame_id,
                timestamp_seconds,
                objects,
                activities,
                scene_description,
                uncertainties
            FROM video_observations
            WHERE source_video = ?
            ORDER BY timestamp_seconds ASC
        """, (source_video,))

        rows = cursor.fetchall()

        if not rows:
            return f"No observations found for video: {source_video}"

        timeline = []

        for row in rows:
            timeline.append({
                "frame_id": row["source_frame_id"],
                "timestamp_seconds": row["timestamp_seconds"],
                "objects": json.loads(row["objects"]),
                "activities": json.loads(row["activities"]),
                "scene_description": row["scene_description"],
                "uncertainties": json.loads(row["uncertainties"])
            })

        return json.dumps(timeline, indent=2)

    finally:
        connection.close()


# --------------------------------
# TOOL 11: GET DRONE TELEMETRY
# --------------------------------

@tool
def get_drone_telemetry(
    timestamp_seconds: float,
    source_video: str = "drone_sample.mp4"
) -> str:
    """Get the closest available simulated drone telemetry record to a video timestamp."""
    connection = get_connection()

    try:
        row = connection.execute("""
            SELECT *
            FROM drone_telemetry
            WHERE source_video = ?
            ORDER BY ABS(timestamp_seconds - ?)
            LIMIT 1
        """, (source_video, timestamp_seconds)).fetchone()

        if row is None:
            return "No drone telemetry records found for this video."

        return json.dumps({
            "requested_timestamp_seconds": timestamp_seconds,
            "matched_telemetry": dict(row),
            "data_type": "simulated"
        }, indent=2)

    finally:
        connection.close()


# --------------------------------
# TOOL 12: GET DRONE FLIGHT PATH
# --------------------------------

@tool
def get_drone_flight_path(source_video: str = "drone_sample.mp4") -> str:
    """Retrieve the complete chronological simulated drone flight path."""
    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT
                timestamp_seconds,
                latitude,
                longitude,
                altitude,
                heading,
                camera_pitch,
                camera_roll,
                speed
            FROM drone_telemetry
            WHERE source_video = ?
            ORDER BY timestamp_seconds
        """, (source_video,)).fetchall()

        if not rows:
            return "No drone flight path records found."

        return json.dumps({
            "source_video": source_video,
            "data_type": "simulated",
            "total_records": len(rows),
            "flight_path": [dict(row) for row in rows]
        }, indent=2)

    finally:
        connection.close()


@tool
def get_video_alerts(
    source_video: str = "drone_sample.mp4",
    severity: str = "all"
) -> str:
    """
    Retrieve security alerts generated for a video.

    Optionally filter alerts by severity:
    High, Medium, Low, Informational, or all.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        if severity.lower() == "all":
            cursor.execute("""
                SELECT *
                FROM video_alerts
                WHERE source_video = ?
                ORDER BY timestamp_seconds ASC
            """, (source_video,))
        else:
            cursor.execute("""
                SELECT *
                FROM video_alerts
                WHERE source_video = ?
                AND LOWER(severity) = LOWER(?)
                ORDER BY timestamp_seconds ASC
            """, (source_video, severity))

        rows = cursor.fetchall()

        alerts = [dict(row) for row in rows]

        return json.dumps({
            "source_video": source_video,
            "severity_filter": severity,
            "total_alerts": len(alerts),
            "alerts": alerts
        }, indent=2)

    finally:
        connection.close()

# --------------------------------
# TOOL 14: GENERATE VIDEO SUMMARY
# --------------------------------

@tool
def summarize_video(source_video: str) -> str:
    """
    Generate a concise summary of a processed video
    using its stored frame-level observations.
    """
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                source_frame_id,
                timestamp_seconds,
                objects,
                activities,
                scene_description,
                uncertainties
            FROM video_observations
            WHERE source_video = ?
            ORDER BY timestamp_seconds ASC
        """, (source_video,))

        rows = cursor.fetchall()

        if not rows:
            return f"No observations found for video: {source_video}"

        all_objects = set()
        all_activities = set()
        all_uncertainties = []

        descriptions = []

        for row in rows:
            objects = json.loads(row["objects"])
            activities = json.loads(row["activities"])
            uncertainties = json.loads(row["uncertainties"])

            all_objects.update(objects)
            all_activities.update(activities)
            all_uncertainties.extend(uncertainties)

            if row["scene_description"]:
                descriptions.append(row["scene_description"])

        first_timestamp = rows[0]["timestamp_seconds"]
        last_timestamp = rows[-1]["timestamp_seconds"]

        summary = {
            "source_video": source_video,
            "total_frames_analyzed": len(rows),
            "observation_start_seconds": first_timestamp,
            "observation_end_seconds": last_timestamp,
            "objects_detected": sorted(all_objects),
            "activities_detected": sorted(all_activities),
            "one_sentence_summary": (
                f"The video contains {len(rows)} analyzed frames "
                f"covering {first_timestamp} to {last_timestamp} seconds, "
                f"with detections including "
                f"{', '.join(sorted(all_objects)) or 'no identified objects'}."
            ),
            "uncertainties": all_uncertainties,
            "data_source": "stored AI-generated frame observations"
        }

        return json.dumps(summary, indent=2)

    finally:
        connection.close()

# --------------------------------
# REGISTER ALL 12 AGENT TOOLS
# --------------------------------

security_tools = [
    search_frames,
    search_events,
    get_telemetry,
    get_alerts,
    summarize_activity,
    get_vehicle_timeline,
    get_security_context,
    get_incident_report,
    search_video_observations,
    get_video_timeline,
    get_drone_telemetry,
    get_drone_flight_path,
    get_video_alerts,
    summarize_video
]

