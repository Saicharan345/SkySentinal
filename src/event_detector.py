
def detect_events(frame_analyses, telemetry_records):
    """
    Combine visual observations with the nearest
    telemetry record and generate security events.
    """

    events = []

    for frame in frame_analyses:
        analysis = frame["analysis"]
        objects = analysis.get("objects", [])

        # Record an event only when an object is detected.
        if not objects:
            continue

        frame_time = frame["timestamp_seconds"]

        # Find the telemetry record closest to this frame.
        nearest_telemetry = min(
            telemetry_records,
            key=lambda record: abs(
                record["timestamp_seconds"] - frame_time
            )
        )

        event = {
            "event_id": f"EVENT_{len(events) + 1:04d}",
            "frame_id": frame["frame_id"],
            "timestamp_seconds": frame_time,
            "event_type": "object_detected",
            "objects": objects,
            "activities": analysis.get("activities", []),
            "security_relevance": analysis.get(
                "security_relevance", "unknown"
            ),
            "summary": analysis.get("summary", ""),
            "telemetry": {
                "latitude": nearest_telemetry["latitude"],
                "longitude": nearest_telemetry["longitude"],
                "altitude_m": nearest_telemetry["altitude_m"],
                "speed_mps": nearest_telemetry["speed_mps"],
                "battery_percent": nearest_telemetry[
                    "battery_percent"
                ],
                "drone_status": nearest_telemetry["drone_status"]
            }
        }

        events.append(event)

    return events
