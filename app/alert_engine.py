
from app.security_config import (
    RESTRICTED_ZONES,
    MONITORED_OBJECTS
)


def evaluate_observation(observation):
    """
    Evaluate an observation against configured security rules.

    Only generate a High severity alert when a monitored object
    is observed in a configured restricted zone.
    """

    alerts = []

    frame_id = observation.get("frame_id")
    timestamp = observation.get("timestamp_seconds")
    location = observation.get("location")
    objects = observation.get("objects", [])

    # Do not generate alerts when location is missing or unknown.
    if not location:
        return alerts

    # Only evaluate configured restricted zones.
    if location not in RESTRICTED_ZONES:
        return alerts

    # Generate alerts for monitored objects.
    for obj in objects:
        if obj in MONITORED_OBJECTS:
            alerts.append({
                "rule": "RESTRICTED_ZONE_ACTIVITY",
                "severity": "High",
                "frame_id": frame_id,
                "timestamp_seconds": timestamp,
                "location": location,
                "object": obj,
                "message": (
                    f"{obj} detected in restricted zone: {location}"
                )
            })

    return alerts
