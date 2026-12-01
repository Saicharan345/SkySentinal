
import math


# Default restricted zone around the simulated mission area.
RESTRICTED_ZONE = {
    "zone_id": "ZONE_001",
    "name": "Restricted Security Perimeter",
    "center_latitude": 16.5062,
    "center_longitude": 80.6480,
    "radius_meters": 20
}


def calculate_distance(lat1, lon1, lat2, lon2):
    """
    Calculate distance between two GPS coordinates
    using the Haversine formula.
    Returns distance in meters.
    """

    earth_radius = 6371000

    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        math.sin(delta_lat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(delta_lon / 2) ** 2
    )

    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    return earth_radius * c


def check_geofence(latitude, longitude, zone=None):
    """
    Check whether a GPS position is inside a restricted zone.
    """

    if zone is None:
        zone = RESTRICTED_ZONE

    distance = calculate_distance(
        latitude,
        longitude,
        zone["center_latitude"],
        zone["center_longitude"]
    )

    is_inside = distance <= zone["radius_meters"]

    return {
        "zone_id": zone["zone_id"],
        "zone_name": zone["name"],
        "distance_meters": round(distance, 2),
        "radius_meters": zone["radius_meters"],
        "inside_restricted_zone": is_inside,
        "status": "INSIDE" if is_inside else "OUTSIDE"
    }


def monitor_geofence(telemetry_records, zone=None):
    """
    Monitor telemetry and generate alerts when the drone
    enters or exits the restricted zone.
    """

    if zone is None:
        zone = RESTRICTED_ZONE

    results = []
    previous_status = "OUTSIDE"

    for record in telemetry_records:

        result = check_geofence(
            record["latitude"],
            record["longitude"],
            zone
        )

        current_status = result["status"]
        transition = None

        if current_status == "INSIDE" and previous_status == "OUTSIDE":
            transition = "ZONE_ENTRY"

        elif current_status == "OUTSIDE" and previous_status == "INSIDE":
            transition = "ZONE_EXIT"

        results.append({
            "timestamp_seconds": record["timestamp_seconds"],
            "latitude": record["latitude"],
            "longitude": record["longitude"],
            **result,
            "transition": transition,
            "severity": "HIGH" if transition == "ZONE_ENTRY" else (
                "MEDIUM" if transition == "ZONE_EXIT" else "NONE"
            )
        })

        previous_status = current_status

    return results
