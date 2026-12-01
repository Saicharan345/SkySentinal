
def generate_alerts(events):
    """
    Generate security alerts based on detected events
    and drone telemetry.
    """

    alerts = []

    for event in events:
        event_id = event["event_id"]
        timestamp = event["timestamp_seconds"]
        telemetry = event["telemetry"]

        # Rule 1: Person detection
        for obj in event.get("objects", []):
            category = obj.get("category", "").lower()

            if category == "person":
                alerts.append({
                    "alert_id": f"ALERT_{len(alerts) + 1:04d}",
                    "event_id": event_id,
                    "timestamp_seconds": timestamp,
                    "severity": "MEDIUM",
                    "alert_type": "PERSON_DETECTED",
                    "message": "A person was detected in the video frame."
                })

            # Rule 2: Vehicle detection
            elif category == "vehicle":
                alerts.append({
                    "alert_id": f"ALERT_{len(alerts) + 1:04d}",
                    "event_id": event_id,
                    "timestamp_seconds": timestamp,
                    "severity": "LOW",
                    "alert_type": "VEHICLE_DETECTED",
                    "message": "A vehicle was detected in the video frame."
                })

        # Rule 3: Low battery
        battery = telemetry.get("battery_percent", 100)

        if battery < 20:
            alerts.append({
                "alert_id": f"ALERT_{len(alerts) + 1:04d}",
                "event_id": event_id,
                "timestamp_seconds": timestamp,
                "severity": "HIGH",
                "alert_type": "LOW_BATTERY",
                "message": f"Drone battery is low: {battery}%."
            })

        # Rule 4: Drone status
        status = telemetry.get("drone_status", "UNKNOWN")

        if status != "ACTIVE":
            alerts.append({
                "alert_id": f"ALERT_{len(alerts) + 1:04d}",
                "event_id": event_id,
                "timestamp_seconds": timestamp,
                "severity": "HIGH",
                "alert_type": "DRONE_STATUS_WARNING",
                "message": f"Drone status requires attention: {status}."
            })

    return alerts
