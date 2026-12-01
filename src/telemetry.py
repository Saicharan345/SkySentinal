
import random
from datetime import datetime, timedelta


def generate_telemetry(
    duration_seconds=15,
    interval_seconds=1
):
    """
    Generate simulated drone telemetry.

    Each record contains timestamp, GPS location,
    altitude, speed, and battery level.
    """

    telemetry_records = []

    start_time = datetime.now()

    latitude = 16.5062
    longitude = 80.6480
    altitude = 30.0
    battery = 100.0

    for second in range(
        0,
        duration_seconds,
        interval_seconds
    ):
        record = {
            "timestamp_seconds": second,
            "timestamp": (
                start_time + timedelta(seconds=second)
            ).isoformat(),
            "latitude": round(
                latitude + random.uniform(-0.0001, 0.0001), 6
            ),
            "longitude": round(
                longitude + random.uniform(-0.0001, 0.0001), 6
            ),
            "altitude_m": round(
                altitude + random.uniform(-1, 1), 2
            ),
            "speed_mps": round(
                random.uniform(0, 5), 2
            ),
            "battery_percent": round(
                max(0, battery - second * 0.1), 2
            ),
            "drone_status": "ACTIVE"
        }

        telemetry_records.append(record)

    return telemetry_records
